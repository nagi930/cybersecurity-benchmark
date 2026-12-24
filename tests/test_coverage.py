import unittest
from pathlib import Path
from cyberbench.coverage import coverage
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]

class CoverageTests(unittest.TestCase):
    def setUp(self):
        self.c=[dict(competency_id="W01-K001",topic_id="W01"),dict(competency_id="W01-K002",topic_id="W01")]
        self.q=[dict(item_id="a",competency_id="W01-K001",level="EL3")]
    def test_counts(self):
        r=coverage(self.c,self.q,[dict(item_id="a",verdict="refuted")])
        self.assertEqual((r["covered"],r["unclassified"]),(1,0))
        self.assertEqual(r["topics"]["W01"]["missing"],["W01-K002"])
    def test_invalid_design(self):
        for bad in ([dict(item_id="x",verdict="mixed")],[dict(item_id="a",verdict="other")],[dict(item_id="a",verdict="mixed")]*2):
            with self.assertRaises(ValueError):
                coverage(self.c,self.q,bad)
    def test_dataset(self):
        rows=[r for p in (ROOT/"blueprint/competencies").glob("*.jsonl") for r in load_records(p)]
        coverage(rows,load_records(ROOT/"dataset/pilot/questions.jsonl"),load_records(ROOT/"dataset/pilot/item_design.jsonl"))
