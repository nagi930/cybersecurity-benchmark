"""Independently check source scope and the feasibility of each collection plan."""
from itertools import permutations
import json
import re
import unittest

from cyberbench.dataset_cli import load_records
from cyberbench.judge import validate_grade
from cyberbench.run_cli import select
from cyberbench.target_input import target_messages
from scripts.selection_report import PILOT, summarize


class TriageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ids = json.loads((PILOT / "triage_items.json").read_text())
        cls.q = {r["item_id"]: r for r in load_records(PILOT / "questions.jsonl")}
        cls.a = {r["item_id"]: r for r in load_records(PILOT / "answers.jsonl")}

    def variants(self, topic):
        for item in self.ids[topic * 4:topic * 4 + 4]:
            yield self.q[item]["scenario"], self.a[item]["reference_answer"]

    def test_isolation_and_independent_changes(self):
        selected = select(list(self.q.values()), PILOT / "triage_items.json")
        self.assertEqual(len(selected), 16)
        self.assertEqual(len({r["item_family_id"] for r in selected}), 4)
        for name in ("conflict", "selection", "contrast", "discrimination"):
            old = json.loads((PILOT / f"{name}_items.json").read_text())
            self.assertTrue(set(old).isdisjoint(self.ids))
        for topic, (source, deadline) in enumerate([(10, 20), (8, 20), (4, 21), (8, 19)]):
            ids = self.ids[topic * 4:topic * 4 + 4]
            self.assertEqual(len({self.q[i]["question"] for i in ids}), 1)
            self.assertEqual(len({self.q[i]["item_family_id"] for i in ids}), 1)
            for n, item in enumerate(ids):
                text = self.q[item]["scenario"]
                self.assertGreaterEqual(len(text.splitlines()), 20)
                self.assertNotIn(item, target_messages(self.q[item])[1]["content"])
                rubrics = self.a[item]["criteria"]
                self.assertEqual([c["points"] for c in rubrics], [2, 3, 2, 3])
                for mask, line, stable, changed in [(1, source, 2, 0), (2, deadline, 0, 2)]:
                    other = ids[n ^ mask]
                    rows = zip(text.splitlines(), self.q[other]["scenario"].splitlines(), strict=True)
                    self.assertEqual([k for k, (x, y) in enumerate(rows, 1) if x != y], [line])
                    compared = self.a[other]["criteria"]
                    self.assertEqual(rubrics[stable]["description"], compared[stable]["description"])
                    self.assertNotEqual(rubrics[changed]["description"], compared[changed]["description"])

    def test_fastest_feasible_order_is_unique(self):
        for topic in range(4):
            for text, answer in self.variants(topic):
                clock, limit = re.search(r"\[(\d\d):00~\d\d:(\d\d) 조사", text).groups()
                jobs = re.findall(r"^([가나다라])  .*? (\d+)분\.(.*)$", text, re.M)
                self.assertEqual(len(jobs), 4)
                durations = {k: int(d) for k, d, _ in jobs}
                deadlines = {k: int(re.search(r":(\d\d)", desc)[1])
                             for k, _, desc in jobs if k in "가나"}
                notice = next(line for line in text.splitlines() if re.search(r"[가나] 작업[에의]", line))
                extended = re.search(r"([가나]) 작업[에의]", notice)[1]
                if "5분 늦춰" in notice:
                    deadlines[extended] += 5
                else:
                    hour, minute = map(int, re.search(r"(\d\d):(\d\d)", notice).groups())
                    deadlines[extended] = 60 * (hour - int(clock)) + minute
                options = []
                for n in range(2, 5):
                    for order in permutations(durations, n):
                        if not {"가", "나"}.issubset(order):
                            continue
                        t, ends = 0, {}
                        for job in order:
                            t += durations[job]
                            ends[job] = t
                        if t <= int(limit) and all(ends[k] <= v for k, v in deadlines.items()):
                            options.append((t, order, ends))
                best = min(row[0] for row in options)
                winners = [row for row in options if row[0] == best]
                self.assertEqual(len(winners), 1)
                _, (first, second), ends = winners[0]
                self.assertIn(f"{first}를 먼저 하고 {second}를", answer)
                self.assertIn(f"{clock}:{ends[first]:02d}, {clock}:{ends[second]:02d}", answer)

    def test_receipt_identifies_a_single_version(self):
        for text, answer in self.variants(0):
            ledger = re.findall(r"worker=(\w+) boot=(\d+) job=(\d+) \| F (\d+)판 \| 대상 U", text)
            self.assertEqual(len(ledger), 2)
            key = re.search(r"U의 보관 원장 \| (\w+/\d+/\d+) ", text)[1]
            matches = [v for *fields, v in ledger if "/".join(fields) == key]
            self.assertEqual(len(matches), 1)
            self.assertEqual("전체가 저장됐습니다" in answer, matches[0] == "17")
            self.assertEqual("알 수 없습니다" in answer, matches[0] == "16")

    def test_environment_disambiguates_request(self):
        for text, answer in self.variants(1):
            env = dict(re.findall(r"(G\d)[은는] (운영|연습)", text))
            req, session, route = re.search(r"게이트웨이 원본 \| req=(\w+) \| auth_session=(\w+) \| 처리 경로 (\w+)", text).groups()
            self.assertIn(f"{env[route]} | req={req}", text)
            self.assertEqual(f"인증 세션 {session}에 연결됩니다" in answer, env[route] == "운영")
            self.assertEqual("좁힐 수 없습니다" in answer, env[route] == "연습")

    def test_clock_range_includes_only_matching_protocol_and_port(self):
        def seconds(time):
            h, m, s = map(int, time.split(":"))
            return 3600 * h + 60 * m + s
        for text, answer in self.variants(2):
            sensor, event, proto, port = re.search(
                r"원본 접속 기록 \| 센서 (\w) \| (\S+) \| (\w+) \| [\d.]+:(\d+)", text).groups()
            target, actual, reading = re.search(
                r"시계 대조표 \| 센서 (\w) \| 사내 기준 ([\d:]+)에 센서 표시 ([\d:]+)", text).groups()
            offsets = [seconds(reading) - seconds(actual)] if target == sensor else range(-30, 31)
            rows = re.findall(r"^([\d:]+)~([\d:]+)  (\w+) (\d+)  (\S+)", text, re.M)
            self.assertEqual(len(rows), 4)
            hosts = {addr for start, end, p, n, addr in rows if (p, n) == (proto, port)
                     and any(seconds(start) <= seconds(event) - d < seconds(end) for d in offsets)}
            self.assertEqual(hosts, {"10.0.0.11", "10.0.0.18"} if "P와 Q입니다" in answer else {"10.0.0.11"})

    def test_verification_must_cover_live_batch(self):
        for text, answer in self.variants(3):
            production = re.search(r"운영 배치 ID는 (B\d)", text)[1]
            verified = re.search(r"검증팀 원본 \| 배치 (B\d)", text)[1]
            self.assertEqual("모두 설명할 수 있습니다" in answer, production == verified)
            self.assertEqual("유보합니다" in answer, production != verified)

    def grade(self, index, points=(2, 3, 2, 3), repeat=0):
        item = self.ids[index]
        verdict = dict(criteria=[dict(criterion_id=f"R{j:02d}", score=x, reason="test")
                                 for j, x in enumerate(points, 1)], critical_errors=[])
        return dict(item_id=item, repeat=repeat, status="graded",
                    **validate_grade(verdict, self.a[item]))

    def test_decisions_schedules_and_follow_up_are_distinct(self):
        grades = [self.grade(i) for i in range(16)]
        grades[0] = self.grade(0, (2, 2, 2, 3))
        grades[1] = self.grade(1, (2, 3, 1, 3))
        grades[2] = self.grade(2, (2, 3, 2, 2))
        grades += [self.grade(i, repeat=1) for i in range(1, 16)]
        report = summarize(grades, 2, suite="triage")
        self.assertEqual(report["correct_decisions"], 31)
        self.assertEqual(report["correct_plans"], 30)
        self.assertEqual(report["complete_reasoning"], 30)
        self.assertEqual(report["complete_follow_up"], 30)
        totals = report["totals"]
        self.assertEqual(totals["evidence"], dict(passed=14, failed=1, incomplete=1))
        self.assertEqual(totals["priority"], dict(passed=13, failed=2, incomplete=1))
        self.assertEqual(totals["all"], dict(passed=6, failed=1, incomplete=1))
        with self.assertRaises(ValueError):
            summarize(grades, 2, suite="conflict")
