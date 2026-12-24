import unittest
from cyberbench.calibration import evaluate

class CalibrationTests(unittest.TestCase):
    def setUp(self):
        self.r=dict(calibration_id="a",item_family_id="f",split="development",expected_scores={"r":10},expected_critical_errors=["e"])
        self.g=dict(calibration_id="a",status="graded",detail=dict(criteria=[dict(criterion_id="r",score=8)],critical_errors=["e","x"]))
    def test_metrics(self):
        m=evaluate([self.r],[self.g])
        self.assertEqual(m["mae"],2)
        self.assertEqual(m["criterion_agreement"],0)
        self.assertEqual(m["critical_precision"],0.5)
        self.assertEqual(m["critical_recall"],1)
    def test_missing(self):
        m=evaluate([self.r],[])
        self.assertEqual(m["coverage"],0)
        self.assertIsNone(m["mae"])
    def test_leakage(self):
        with self.assertRaises(ValueError):
            evaluate([self.r,dict(self.r,calibration_id="b",split="validation")],[])
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            evaluate([self.r,self.r],[])
