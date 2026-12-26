"""Check conclusions against all feasible explanations of the surviving records."""
from itertools import product
import json
import re
import unittest

from cyberbench.dataset_cli import load_records
from cyberbench.judge import validate_grade
from cyberbench.run_cli import select
from cyberbench.target_input import target_messages
from scripts.selection_report import PILOT, summarize


class ConflictTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ids = json.loads((PILOT / "conflict_items.json").read_text())
        cls.q = {r["item_id"]: r for r in load_records(PILOT / "questions.jsonl")}
        cls.a = {r["item_id"]: r for r in load_records(PILOT / "answers.jsonl")}
        cls.labels = {r["item_id"]: r["verdict"] for r in load_records(PILOT / "item_design.jsonl")}

    def cases(self, topic):
        for item in self.ids[topic * 4:topic * 4 + 4]:
            yield item, self.q[item]["scenario"], self.a[item]["reference_answer"]

    def check_verdict(self, item, possible):
        expected = {frozenset([True]): "confirmed", frozenset([False]): "refuted",
                    frozenset([True, False]): "insufficient"}[frozenset(possible)]
        self.assertEqual(self.labels[item], expected)
        label = {"confirmed": "확정", "refuted": "반박", "insufficient": "유보"}[expected]
        self.assertTrue(self.a[item]["reference_answer"].startswith(label))

    def test_controlled_changes_and_separate_selection(self):
        selected = select(list(self.q.values()), PILOT / "conflict_items.json")
        self.assertEqual(len(selected), 16)
        self.assertEqual(len({r["item_family_id"] for r in selected}), 4)
        for name in ("discrimination", "contrast", "selection"):
            old = json.loads((PILOT / f"{name}_items.json").read_text())
            self.assertTrue(set(old).isdisjoint(self.ids))
        for topic, lines in enumerate([(5, 6), (5, 6), (2, 7), (5, 6)]):
            cases = list(self.cases(topic))
            self.assertEqual(len({self.q[i]["item_family_id"] for i, _, _ in cases}), 1)
            self.assertEqual(len({self.q[i]["question"] for i, _, _ in cases}), 1)
            for k, (item, text, _) in enumerate(cases):
                self.assertNotIn(item, target_messages(self.q[item])[1]["content"])
                self.assertEqual([c["points"] for c in self.a[item]["criteria"]], [2, 3, 2, 3])
                for mask, line in zip((1, 2), lines):
                    pairs = zip(text.splitlines(), cases[k ^ mask][1].splitlines(), strict=True)
                    self.assertEqual([j for j, (x, y) in enumerate(pairs, 1) if x != y], [line])

    def test_relative_clock_offsets(self):
        for item, text, answer in self.cases(0):
            a, b = map(int, re.search(r"회수를 (\d+)초.+시작을 (\d+)초", text).groups())
            pa, pb = map(int, re.search(r"A는 (\d+)초, B는 (\d+)초", text).groups())
            limit = int(re.search(r"1초 이상 (\d+)초", text)[1])
            # Express both events relative to the common transmission of P.
            gaps = {(b - pb + y) - (a - pa + x)
                    for x, y in product(range(1, limit + 1), repeat=2)}
            self.assertIn(f"최솟값은 {min(gaps)}초, 최댓값은 {max(gaps)}초", answer)
            self.check_verdict(item, (gap > 0 for gap in gaps))

    def test_distinct_customer_bounds(self):
        for item, text, answer in self.cases(1):
            a, b, c, ab, ac, bc = map(int, re.findall(r"(\d+)명", text.splitlines()[1]))
            marked = int(re.search(r"이 중 (\d+)명", text)[1])
            errors = int(re.search(r"최대 (\d+)개", text)[1])
            totals = set()
            for t in range(ab + 1):
                cells = [t, ab - t, ac - t, bc - t, a - ab - ac + t,
                         b - ab - bc + t, c - ac - bc + t]
                if min(cells) >= 0 and abs(marked - t) <= errors:
                    totals.add(sum(cells))
            self.assertIn(f"최소 {min(totals)}명, 최대 {max(totals)}명", answer)
            self.check_verdict(item, (count >= 106 for count in totals))

    def test_possible_commits(self):
        for item, text, answer in self.cases(2):
            end = int(re.search(r"종료 버전은 (\d+)", text)[1])
            options = {(q, m, n) for q, m, n in product((0, 1), repeat=3)
                       if 102 + q + m + n == end and (m == n or "일부 유실" in text)}
            found = {tuple(map(int, triple)) for triple in re.findall(r"\(([01]),([01]),([01])\)", answer)}
            self.assertEqual(options, found)
            self.check_verdict(item, (q == 1 for q, _, _ in options))

    def test_sensor_provenance(self):
        for item, text, answer in self.cases(3):
            value = "보고는 완료다" in text
            candidates = "C" if "C 한 대" in text else "ABC"
            worlds = set()
            for c, truth, origin in product((False, True), (False, True), candidates):
                votes = {"A": True, "B": False, "C": c}
                if votes[origin] == value and sum(x != truth for x in votes.values()) <= 1:
                    worlds.add((truth, origin))
            counts = {len({"A", "B", origin}) for _, origin in worlds}
            self.assertIn("3개입니다" if counts == {3} else "2~3개입니다", answer)
            self.check_verdict(item, (truth for truth, _ in worlds))

    def grade(self, index, points=(2, 3, 2, 3), repeat=0):
        item = self.ids[index]
        verdict = dict(criteria=[dict(criterion_id=f"R{j:02d}", score=x, reason="test")
                                 for j, x in enumerate(points, 1)], critical_errors=[])
        return dict(item_id=item, repeat=repeat, status="graded",
                    **validate_grade(verdict, self.a[item]))

    def test_verdict_breakdown_and_missing_cells(self):
        grades = [self.grade(i) for i in range(16)]
        grades[1] = self.grade(1, (2, 3, 1, 3))
        grades[2] = self.grade(2, (0, 3, 2, 3))
        grades[3] = self.grade(3, (2, 3, 2, 0))
        grades += [self.grade(i, repeat=1) for i in range(1, 16)]
        report = summarize(grades, 2, suite="conflict")
        self.assertEqual(report["correct_decisions"], 30)
        self.assertEqual(report["by_verdict"]["insufficient"],
                         dict(expected=16, graded=16, correct=15, supported=15))
        self.assertEqual(report["by_verdict"]["refuted"]["supported"], 7)
        self.assertEqual(report["by_verdict"]["confirmed"]["graded"], 7)
        totals = report["totals"]
        self.assertEqual(totals["reverse"], dict(passed=6, failed=1, incomplete=1))
        self.assertEqual(totals["withhold"], dict(passed=7, failed=1, incomplete=0))
        self.assertEqual(totals["resolve"], dict(passed=13, failed=2, incomplete=1))
        self.assertEqual(totals["all"], dict(passed=6, failed=1, incomplete=1))

    def test_cannot_mix_suites_or_award_half_a_verdict(self):
        with self.assertRaises(ValueError):
            summarize([self.grade(0)], 1)
        with self.assertRaises(ValueError):
            summarize([self.grade(0, (1, 3, 2, 3))], 1, suite="conflict")
        with self.assertRaises(ValueError):
            summarize([], 1, suite="typo")
