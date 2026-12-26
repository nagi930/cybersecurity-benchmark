import csv
import json
import tempfile
import unittest
from pathlib import Path

from cyberbench.judge import judge_messages
from cyberbench.storage import digest
from scripts.human_review import FIELDS, compare, export, judge_grades, load_cases, read_scores

Q = dict(item_id="a", item_family_id="family", question="question", scenario="scenario")
A = dict(item_id="a", reference_answer="reference", critical_errors=["mistake"],
         criteria=[dict(criterion_id=k, points=v, description="label", evidence_ids=[])
                   for k, v in [("R01", 6), ("R02", 4)]])
CASES = {"C1": (("judge_cases", "hidden"), Q, A, "response")}
ROWS = [["C1", "R01", 6, "5", "CE1", ""], ["C1", "R02", 4, "0", "", ""]]


class HumanReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)

    def read(self, rows):
        path = self.path / "scores.csv"
        with path.open("w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows([FIELDS] + rows)
        return read_scores(CASES, path)

    def test_blind_sheet_no_overwrite(self):
        folder = self.path / "blind"
        export(CASES, folder)
        for p in folder.iterdir():
            text = p.read_text(encoding="utf-8-sig")
            self.assertNotIn("hidden", text)
            self.assertNotIn("judge_cases", text)
        with self.assertRaises(FileExistsError):
            export(CASES, folder)
        with self.assertRaisesRegex(ValueError, "no completed"):
            read_scores(CASES, folder / "scores.csv")

    def test_rejects_invalid_or_partial_labels(self):
        for rows in [ROWS[:1], ROWS + ROWS, [["C2", *ROWS[0][1:]], ROWS[1]],
                     [["C1", "R01", 6, 7, "-", ""], ROWS[1]],
                     [["C1", "R01", 6, 3, "CE2", ""], ROWS[1]],
                     [["C1", "R01", 6, 3, "", ""], ROWS[1]],
                     [["C1", "R01", 7, 3, "-", ""], ROWS[1]]]:
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                self.read(rows)

    def test_missing_judge_not_zero_and_mismatch_reported(self):
        reviewed = self.read(ROWS)
        missing = compare(CASES, reviewed, {})["metrics"]
        self.assertIsNone(missing["mae"])
        self.assertEqual(missing["coverage"], 0)
        g = dict(status="graded", calibration_id="C1", detail=dict(
            criteria=[dict(criterion_id="R01", score=3), dict(criterion_id="R02", score=0)],
            critical_errors=[]))
        report = compare(CASES, reviewed, {"C1": g})
        self.assertEqual(report["metrics"]["mae"], 2)
        self.assertEqual(report["metrics"]["criterion_agreement"], 0.5)
        self.assertTrue(report["differences"][0]["critical_disagreement"])
        self.assertEqual(report["differences"][0]["human_judge"], {"R01": [5, 3]})

    def test_calibration_digest_required(self):
        for name in ("development", "judge_cases"):
            folder = self.path / "calibration" / name
            folder.mkdir(parents=True)
            log = folder / "calibration_grades.jsonl"
            log.write_text("")
        g = dict(calibration_id="hidden", status="judge_error")
        log.write_text(json.dumps(g))
        with self.assertRaisesRegex(ValueError, "unverified"):
            judge_grades(CASES, self.path, False)
        g["case_digest"] = digest(judge_messages(Q, A, "response", []))
        log.write_text(json.dumps(g))
        self.assertEqual(judge_grades(CASES, self.path, False)["C1"]["status"], "judge_error")

    def test_review_order_covers_items_before_repeats(self):
        cases = load_cases()
        ids = [q["item_id"] for _, q, _, _ in cases.values()]
        self.assertEqual(len(set(ids[:len(set(ids))])), len(set(ids)))

    def test_target_must_match_graded_response(self):
        cases = {"C1": (("strong", "a", 0), Q, A, "response")}
        for name in ("weak", "strong"):
            folder = self.path / name / "judge"
            folder.mkdir(parents=True)
            fingerprint = digest(judge_messages(Q, A, "", []))
            (folder / "judge_manifest.json").write_text(json.dumps({"items": {"a": fingerprint}}))
            grades = folder / "grades.jsonl"
            grades.write_text("")
        g = dict(status="graded", item_id="a", repeat=0, response_sha256=digest(["ok", "old"]))
        grades.write_text(json.dumps(g))
        with self.assertRaisesRegex(ValueError, "data changed"):
            judge_grades(cases, self.path, True)
        g["response_sha256"] = digest(["ok", "response"])
        grades.write_text(json.dumps(g))
        self.assertIn("C1", judge_grades(cases, self.path, True))
