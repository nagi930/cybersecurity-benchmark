"""Twelfth-batch scenarios and the facts that their answers state."""
import ipaddress
import sys
import unittest
from datetime import date
from pathlib import Path
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scenarios.practical_12 import build

class PracticalBatch12Tests(unittest.TestCase):
    def setUp(self):
        self.built=build()
        self.q={r["item_id"]:r for r in load_records(ROOT/"dataset/pilot/questions.jsonl")}
        self.a={r["item_id"]:r["reference_answer"] for r in load_records(ROOT/"dataset/pilot/answers.jsonl")}
    def test_published_text_is_generated_text(self):
        for item,(text,_) in self.built.items():
            self.assertEqual(self.q[item]["scenario"],text,item)
    def test_backup_target_is_outside_contract(self):
        net=ipaddress.ip_network("203.0.113.0/28")
        self.assertIn(ipaddress.ip_address("203.0.113.8"),net)
        self.assertNotIn(ipaddress.ip_address("203.0.113.18"),net)
        self.assertEqual(date(2026,12,19).weekday(),5)
    def test_covered_days(self):
        f=self.built["COM-C23-004"][1]
        patched=date(2026,12,18)
        self.assertEqual(((patched-date(2026,11,8)).days,(patched-date(2026,11,24)).days),(f["window"],f["fw"]))
    def test_report_rates(self):
        shown=[f"{x:.1f}%" for pair in self.built["COM-C22-001"][1].values() for x in pair]
        for part in shown:
            self.assertIn(part,self.a["COM-C22-001"])
    def test_sizes_and_counts(self):
        self.assertAlmostEqual(self.built["COM-C25-003"][1]["raw"],3.84)
        self.assertEqual(self.built["COM-C25-004"][1]["total"],140)
        self.assertEqual(self.built["COM-C21-002"][1]["missing"],14)

if __name__=="__main__":
    unittest.main()
