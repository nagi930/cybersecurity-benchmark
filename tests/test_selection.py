"""Verify the four scenario grids against independent calculations."""
from fractions import Fraction
from itertools import product
import json
import re
import unittest

from cyberbench.dataset_cli import load_records
from cyberbench.judge import validate_grade
from cyberbench.run_cli import select
from cyberbench.target_input import target_messages
from scripts.selection_report import PILOT, summarize


class SelectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = json.loads((PILOT / "selection_items.json").read_text())
        cls.q = {r["item_id"]: r for r in load_records(PILOT / "questions.jsonl")}
        cls.a = {r["item_id"]: r for r in load_records(PILOT / "answers.jsonl")}

    def variants(self, topic):
        for item in self.items[topic * 4:topic * 4 + 4]:
            yield self.q[item]["scenario"], self.a[item]["reference_answer"]

    def test_separate_list_and_factorial_design(self):
        self.assertEqual(len(set(self.items)), 16)
        path = PILOT / "selection_items.json"
        selected = select(list(self.q.values()), path)
        self.assertEqual({x["item_id"] for x in selected}, set(self.items))
        for original in ("contrast", "discrimination"):
            old = json.loads((PILOT / f"{original}_items.json").read_text())
            self.assertTrue(set(self.items).isdisjoint(old))
        families = set()
        for topic, (key, noise) in enumerate([(9, 11), (5, 6), (7, 4), (10, 11)]):
            ids = self.items[4 * topic:4 * topic + 4]
            groups = {self.q[i]["item_family_id"] for i in ids}
            self.assertEqual(len(groups), 1)
            families.update(groups)
            self.assertEqual(len({self.q[i]["question"] for i in ids}), 1)
            rows = [s.splitlines() for s, _ in self.variants(topic)]
            for n, item in enumerate(ids):
                self.assertNotIn(item, target_messages(self.q[item])[1]["content"])
                self.assertEqual([c["points"] for c in self.a[item]["criteria"]], [2, 3, 2, 3])
                for mask, line in [(1, key), (2, noise)]:
                    changes = [i for i, (u, v) in enumerate(zip(rows[n], rows[n ^ mask], strict=True), 1)
                               if u != v]
                    self.assertEqual(changes, [line])
                self.assertEqual(self.a[item]["reference_answer"], self.a[ids[n ^ 2]]["reference_answer"])
        self.assertEqual(len(families), 4)

    def test_tenant_attribution(self):
        for scenario, answer in self.variants(0):
            anchor, commit = map(int, re.findall(r"변경 완료 (\d+)초", scenario))
            requests = re.findall(r"^([ab])\s+(\d+)초\s+\S+\s+K9", scenario, re.M)
            matches = [(offset, row) for offset in (4, 6) for row, start in requests
                       if 1 <= anchor - offset <= 3 and 1 <= commit - offset - int(start) <= 3]
            self.assertEqual(len(matches), 1)
            offset, row = matches[0]
            self.assertIn(f"DB가 {offset}초", answer)
            self.assertIn(f"{row}만 1~3초", answer)
            self.assertEqual(row == "a", "한 건 확인됩니다" in answer)

    def test_all_queue_sizes(self):
        for scenario, answer in self.variants(1):
            counts = re.findall(r"^(?:A|B)\s+(\d+)\((\d+)\)\s+(\d+)\((\d+)\)", scenario, re.M)
            queues = []
            for h, tp, l, lp in (map(int, row) for row in counts):
                queues.append([Fraction(tp, h)] * h + [Fraction(lp, l)] * l)
            a, b = queues
            diff = {k: sum(a[:k]) - sum(b[:k]) for k in range(1, 121)}
            winning = {k for k in diff if diff[k] > 0}
            ties = {k for k in diff if not diff[k]}
            if diff[32] > 0:
                self.assertEqual(winning, set(range(21, 40)) | set(range(57, 121)))
                self.assertEqual(ties, {40, 56})
                self.assertIn("21~39와 57~120", answer)
            else:
                self.assertEqual(winning, set(range(65, 121)))
                self.assertEqual(ties, {64})
                self.assertIn("65~120", answer)
            self.assertIn(f"={sum(b[:32])}건", answer)

    def test_permission_requests(self):
        for scenario, answer in self.variants(2):
            rules = re.findall(r"^([1-5]) (허용|거부)\s+(\S+)\s+(\S.*)$", scenario, re.M)
            self.assertEqual(len(rules), 5)

            def granted(user, change, requested):
                remaining = set(requested)
                for no, mode, name, rights in rules:
                    if (no, change) in (("2", "가"), ("5", "나")):
                        continue
                    if no == "2" and change == "다":
                        mode = "거부"
                    if name not in (user, "팀") and (user, name, mode) != ("민", "임시", "거부"):
                        continue
                    matched = remaining.intersection(rights.split("와 "))
                    if matched and mode == "거부":
                        return False
                    remaining -= matched
                    if not remaining:
                        return True
                return False

            approved = []
            for change in ("원본", "가", "나", "다"):
                rows = [[granted(user, change, req) for req in
                         (["읽기"], ["쓰기"], ["읽기", "쓰기"])] for user in ("민", "준")]
                if rows == [[True, False, False], [True] * 3]:
                    approved.append(change)
                label = change if change == "원본" else f"({change})"
                result = ["허용" if b else "거부" for row in rows for b in row]
                self.assertIn(f"| {label} | {', '.join(result[:3])} | {', '.join(result[3:])} |", answer)
            self.assertIn(approved, [["가", "다"], ["다"]])
            self.assertEqual("가와 다를 승인" in answer, "가" in approved)

    def test_minimum_cost_is_unique(self):
        for scenario, answer in self.variants(3):
            edges = re.findall(r"^([A-Z]) → ([A-Z]) +(\d+)$", scenario, re.M)
            self.assertEqual(len(edges), 8)
            costs = {}
            for removed in product((False, True), repeat=len(edges)):
                active = {"W", "C"}  # X must lose its own registration.
                cuts = {f"{a} → {b}" for skip, (a, b, _) in zip(removed, edges) if skip}
                while True:
                    more = {b for skip, (a, b, _) in zip(removed, edges) if not skip and a in active}
                    if more <= active:
                        break
                    active.update(more)
                if set("WABC") <= active and "X" not in active:
                    costs[tuple(sorted(cuts))] = 1 + sum(int(w) for skip, (_, _, w)
                                                        in zip(removed, edges) if skip)
            value = min(costs.values())
            plans = [plan for plan, cost in costs.items() if cost == value]
            self.assertEqual(len(plans), 1)
            self.assertIn(f"최소 비용은 {value}", answer)
            self.assertEqual(set(re.findall(r"[A-Z] → [A-Z]", answer.splitlines()[0])), set(plans[0]))

    def grade(self, item, scores=(2, 3, 2, 3), errors=(), repeat=0):
        detail = dict(criteria=[dict(criterion_id=f"R{n:02d}", score=v, reason="test")
                                for n, v in enumerate(scores, 1)], critical_errors=list(errors))
        return dict(item_id=item, repeat=repeat, status="graded", **validate_grade(detail, self.a[item]))

    def test_irrelevant_reason_and_secondary_points_are_separate(self):
        grades = [self.grade(i) for i in self.items]
        grades[0] = self.grade(self.items[0], (2, 3, 1, 3))
        grades[4] = self.grade(self.items[4], (2, 3, 2, 0))
        totals = summarize(grades, 1)["totals"]
        self.assertEqual([totals[k]["passed"] for k in ("change", "keep", "all")], [8, 7, 3])

    def test_missing_repeat_and_critical_error(self):
        grades = [self.grade(i) for i in self.items]
        grades[0] = self.grade(self.items[0], errors=["CE1"])
        grades += [dict(item_id=self.items[0], repeat=1, status="judge_error")]
        grades += [self.grade(i, repeat=1) for i in self.items[1:]]
        totals = summarize(grades, 2)["totals"]
        for metric in ("change", "keep"):
            self.assertEqual(totals[metric], dict(passed=14, failed=1, incomplete=1))
        self.assertEqual(totals["all"], dict(passed=6, failed=1, incomplete=1))

    def test_correct_decision_can_lack_support(self):
        grades = [self.grade(i) for i in self.items]
        grades[0] = self.grade(self.items[0], (2, 2, 2, 3))
        grades[1] = self.grade(self.items[1], (1, 3, 2, 3))
        grades[2] = self.grade(self.items[2], errors=["CE1"])
        report = summarize(grades, 1)
        self.assertEqual(report["correct_decisions"], 14)
        self.assertEqual(report["totals"]["change"]["passed"], 6)
        self.assertEqual(report["totals"]["all"]["passed"], 3)

    def test_reject_invalid_input(self):
        grade = self.grade(self.items[0])
        for bad in ([grade, grade], [dict(grade, repeat=1)], [dict(grade, item_id="other")],
                    [dict(grade, score=0)], [dict(grade, status="not_a_status")]):
            with self.assertRaises(ValueError):
                summarize(bad, 1)
