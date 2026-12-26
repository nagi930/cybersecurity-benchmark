"""Regression checks for the published point components and evidence boundaries."""
import json
import unittest
from pathlib import Path

from cyberbench.calibration_checks import check_calibration
from cyberbench.dataset_cli import load_records
from cyberbench.judge import judge_messages, validate_grade
from cyberbench.quality_checks import allowed_scores

ROOT = Path(__file__).resolve().parents[1]


class ScoringTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        def items(name):
            rows = load_records(ROOT / f"dataset/pilot/{name}.jsonl")
            return {r["item_id"]: r for r in rows}

        cls.answers = items("answers")
        cls.questions = items("questions")
        cls.traces = items("derivations")

    def test_unattainable_intermediate_score_is_rejected(self):
        c = dict(criterion_id="R01", points=5, evidence_ids=[],
                 description="기준; 판정 3점, 근거 2점; 미충족 또는 모순 요소 0점.")
        self.assertEqual(allowed_scores(c), [0, 2, 3, 5])
        answer = dict(reference_answer="답", criteria=[c], critical_errors=[])
        messages = judge_messages(dict(question="질문"), answer, "응답", [])
        self.assertEqual(json.loads(messages[1]["content"])["allowed_scores"]["R01"], [0, 2, 3, 5])
        for n in (1, 4):
            with self.assertRaisesRegex(ValueError, "invalid criterion score"):
                validate_grade(dict(criteria=[dict(criterion_id="R01", score=n, reason="부분")],
                                    critical_errors=[]), answer)

    def test_existing_alternative_is_not_an_additive_component(self):
        c = dict(points=5, description="기준; 판정 3점, 근거 2점; 일부만 설명하면 1점; 미충족 0점.")
        self.assertEqual(allowed_scores(c), [0, 1, 2, 3, 5])
        self.assertEqual(list(allowed_scores(dict(points=2))), [0, 1, 2])

    def test_calibration_and_judge_agree_on_indivisible_award(self):
        rows = load_records(ROOT / "dataset/calibration/authoring_probes.jsonl")
        probe = next(r for r in rows if r["item_id"] == "REL-R09-001" and r["variant"] == "conclusion")
        key = probe["item_id"]
        self.assertEqual(json.loads(probe["candidate"]), {"verdict": "unknown"})
        self.assertEqual(probe["expected_scores"]["R02"], 3)
        probe["expected_scores"]["R02"] = 1
        errors = check_calibration(ROOT, [probe], [self.questions[key]], [self.answers[key]])
        self.assertTrue(any("R02" in e for e in errors))

    def test_pilot_scores_have_explicit_parts(self):
        for item, answer in self.answers.items():
            self.assertEqual(sum(c["points"] for c in answer["criteria"]), 10, item)
            for criterion in answer["criteria"]:
                scores = allowed_scores(criterion)
                label = f"{item}/{criterion['criterion_id']}"
                self.assertNotIsInstance(scores, range, label)
                self.assertEqual((scores[0], scores[-1]), (0, criterion["points"]), label)

    def test_no_path_is_assigned_to_the_missing_account_record(self):
        item = "EDR-E34-001"
        text = self.answers[item]["reference_answer"]
        self.assertIn("다섯 건 중 네 건", text)
        self.assertIn("경로별 대응은 미제시", text)
        claims = self.traces[item]["claims"]
        linked = [c for c in claims if "경로별 대응" in c["answer_quote"]]
        self.assertTrue(any({4, 8, 13} <= set(c["scenario_lines"]) for c in linked))

    def test_session_table_retains_each_case_and_earlier_deadline(self):
        text = self.answers["WAF-W16-002"]["reference_answer"].replace("**", "")
        for n in range(1, 6):
            self.assertEqual(text.count(f"| s{n} |"), 1)
        s4 = next(row for row in text.splitlines() if row.startswith("| s4 |"))
        self.assertIn("18:15", s4)
        self.assertIn("18:30", s4)
        self.assertIn("16:00", next(row for row in text.splitlines() if row.startswith("| s5 |")))

    def test_specific_derivations(self):
        for item, trace in self.traces.items():
            for claim in trace["claims"]:
                self.assertNotEqual(claim["reasoning"], "자료와 근거를 이어 판단합니다.", item)
                for n in claim["scenario_lines"]:
                    self.assertTrue(self.questions[item]["scenario"].splitlines()[n-1].strip(), item)

    def test_triage_explains_both_deadlines(self):
        for item in json.loads((ROOT / "dataset/pilot/triage_items.json").read_text()):
            self.assertIn("최종 기한", self.questions[item]["question"])
            self.assertIn("최종 기한", self.answers[item]["criteria"][3]["description"])

    def test_complete_markdown_table_rows(self):
        for key in ("EDR-E18-003", "XPL-EX02-001", "WAF-W16-002"):
            width = None
            for row in self.answers[key]["reference_answer"].splitlines():
                if not row.startswith("|"):
                    width = None
                    continue
                cells = row.replace("\\|", "").count("|")
                if width is None:
                    width = cells
                self.assertEqual(cells, width, key)
