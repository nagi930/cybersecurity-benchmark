import unittest
from pathlib import Path
from cyberbench.calibration_checks import check_calibration
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]
LIMITS=dict(conclusion=5,hedge=2,misconception=5)

class ProbeTests(unittest.TestCase):
    def setUp(self):
        self.p=load_records(ROOT/"dataset/calibration/authoring_probes.jsonl")
        self.q,self.a=(load_records(ROOT/f"dataset/pilot/{n}.jsonl") for n in ("questions","answers"))
    def test_valid(self):
        self.assertEqual(check_calibration(ROOT,self.p,self.q,self.a),[])
    def test_limits(self):
        for r in self.p:
            with self.subTest(r["calibration_id"]):
                self.assertLessEqual(sum(r["expected_scores"].values()),LIMITS[r["variant"]])
                if r["variant"]=="misconception":
                    self.assertTrue(r["expected_critical_errors"])
    def test_designed_and_advanced_items_are_probed(self):
        designed={r["item_id"] for r in load_records(ROOT/"dataset/pilot/item_design.jsonl")}
        advanced={r["item_id"] for r in self.q if r["level"] in ("EL4","EL5")}
        for name in LIMITS:
            self.assertEqual({r["item_id"] for r in self.p if r["variant"]==name},designed|advanced)
