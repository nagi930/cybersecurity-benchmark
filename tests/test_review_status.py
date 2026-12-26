import csv
import io
import re
import unittest

from scripts.review_status import ROOT, progress_table, records, write_rights


class ReviewStatusTests(unittest.TestCase):
    def test_expert_review_matches_current_rubric(self):
        answers = {a["item_id"]: a for a in records("pilot/answers.jsonl")}
        with (ROOT / "docs/expert-review.csv").open(encoding="utf-8", newline="") as f:
            reviews = list(csv.DictReader(f))
        self.assertTrue(reviews)
        self.assertEqual(len({r["번호"] for r in reviews}), len(reviews))
        for r in reviews:
            with self.subTest(row=r["번호"], item=r["문항"]):
                self.assertNotIn(None, r)
                self.assertNotIn(None, r.values())
                answer = answers[r["문항"]]
                excerpt = r["지금 답안의 문장"]
                self.assertTrue(excerpt.strip())
                self.assertIn(excerpt, answer["reference_answer"])
                label = r["관련 채점 기준"]
                if label == "배점 없음":
                    self.assertTrue(r["다르면 고칠 곳"].strip())
                    continue
                match = re.fullmatch(r"(R\d+(?:, R\d+)*) \((\d+)점\)", label)
                self.assertIsNotNone(match, label)
                ids = match[1].split(", ")
                self.assertEqual(len(ids), len(set(ids)))
                points = {c["criterion_id"]: c["points"] for c in answer["criteria"]}
                self.assertFalse(set(ids) - points.keys())
                self.assertEqual(int(match[2]), sum(points[k] for k in ids))

    def test_progress_matches_data(self):
        self.assertIn(progress_table(), (ROOT / "docs/progress.md").read_text(encoding="utf-8"),
                      "Refresh the data table with python3 scripts/review_status.py")

    def test_rights_inventory_matches_source_check(self):
        stream = io.StringIO()
        write_rights(stream)
        stream.seek(0)
        inventory = list(csv.DictReader(stream))
        self.assertEqual(len(inventory), len(records("pilot/sources.jsonl")))
        pairs = []
        for row in inventory:
            self.assertTrue(row["host"])
            ids = row["evidence_ids"].split()
            self.assertEqual(len(ids), int(row["quote_count"]))
            pairs.extend((eid, row["source_id"]) for eid in ids)
        with (ROOT / "docs/source-check.csv").open(encoding="utf-8", newline="") as f:
            self.assertCountEqual(pairs, [(r["evidence_id"], r["source_id"]) for r in csv.DictReader(f)])
