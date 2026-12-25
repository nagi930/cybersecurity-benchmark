import unittest
from pathlib import Path
from cyberbench.calibration_checks import check_calibration
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]

class CalibrationChecksTests(unittest.TestCase):
    def setUp(self):
        self.r=load_records(ROOT/"dataset/calibration/development.jsonl")
        self.q=load_records(ROOT/"dataset/pilot/questions.jsonl")
        self.a=load_records(ROOT/"dataset/pilot/answers.jsonl")
    def check(self,release=False):
        return check_calibration(ROOT,self.r,self.q,self.a,release)
    def test_draft(self):
        self.assertEqual(self.check(),[])
    def test_release(self):
        self.assertTrue(self.check(True))
    def test_overflow(self):
        self.r[0]["expected_scores"]["R01"]=9
        self.assertTrue(any("invalid expected scores" in e for e in self.check()))
    def test_family(self):
        self.r[0]["item_family_id"]="other"
        self.assertTrue(any("family mismatch" in e for e in self.check()))
    def test_unknown_error(self):
        self.r[0]["expected_critical_errors"]=["unknown"]
        self.assertTrue(any("unknown critical error" in e for e in self.check()))
