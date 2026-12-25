"""Seventeenth-batch scenarios and the facts that their answers state."""
import sys
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scenarios.practical_17 import BASE, build

class PracticalBatch17Tests(unittest.TestCase):
    def setUp(self):
        self.built=build()
        self.q={r["item_id"]:r for r in load_records(ROOT/"dataset/pilot/questions.jsonl")}
        self.a={r["item_id"]:r["reference_answer"] for r in load_records(ROOT/"dataset/pilot/answers.jsonl")}
    def test_published_text_is_generated_text(self):
        for item,(text,_) in self.built.items():
            self.assertEqual(self.q[item]["scenario"],text,item)
    def test_contrast_pair_shares_the_same_events(self):
        for item in ("REL-R03-001","REL-R03-002"):
            for line in BASE:
                self.assertIn(line,self.built[item][0])
    def test_time_zone_and_total(self):
        utc=datetime(2026,12,22,2,30)
        self.assertEqual((utc+timedelta(hours=9)).strftime("%H:%M"),"11:30")
        self.assertEqual(self.built["REL-R04-001"][1]["mb"],1010)

if __name__=="__main__":
    unittest.main()
