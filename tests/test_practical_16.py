"""Sixteenth-batch scenarios and the facts that their answers state."""
import sys
import unittest
from pathlib import Path
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scenarios.practical_16 import AL, LAST, build

class PracticalBatch16Tests(unittest.TestCase):
    def setUp(self):
        self.built=build()
        self.q={r["item_id"]:r for r in load_records(ROOT/"dataset/pilot/questions.jsonl")}
        self.a={r["item_id"]:r["reference_answer"] for r in load_records(ROOT/"dataset/pilot/answers.jsonl")}
    def test_published_text_is_generated_text(self):
        for item,(text,_) in self.built.items():
            self.assertEqual(self.q[item]["scenario"],text,item)
    def test_prefetch_counts(self):
        self.assertEqual((len(LAST),self.built["EDR-E34-001"][1]["hidden"]),(8,6))
        self.assertEqual(sum(t.startswith("12/23") for t in LAST),4)
        self.assertEqual(LAST,sorted(LAST))
    def test_encryption_cost(self):
        f=self.built["EDR-E34-004"][1]
        self.assertEqual((f["plan3"],f["plan_c"]),(24,3))
        self.assertIn("24GB",self.a["EDR-E34-004"])
    def test_same_scores_need_context(self):
        a={i:(s,c) for i,s,c,_,_ in AL}
        self.assertEqual(a["q1"],a["q4"])

if __name__=="__main__":
    unittest.main()
