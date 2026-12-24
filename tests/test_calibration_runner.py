import json
import tempfile
import unittest
from pathlib import Path
from cyberbench.calibration_runner import calibrate
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]

class Mock:
    def __init__(self,criteria):
        self.criteria=criteria
    def complete(self,*args):
        return {"choices":[{"message":{"content":json.dumps({"criteria":[{"criterion_id":i,"score":0,"reason":"fixture"} for i in self.criteria],"critical_errors":[]})},"finish_reason":"stop"}]}

class CalibrationRunnerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.r=load_records(ROOT/"dataset/calibration/development.jsonl")
        self.q,self.a,self.e=[load_records(ROOT/f"dataset/pilot/{n}.jsonl") for n in ("questions","answers","evidence")]
        self.client=Mock(list(self.r[0]["expected_scores"]))
    def execute(self,split="development"):
        return calibrate(ROOT,self.client,"mock",self.r,self.q,self.a,self.e,self.tmp.name,split)
    def test_report(self):
        report=self.execute()
        self.assertEqual(report["metrics"]["graded"],5)
        # The mock scores zero, so the error is the mean expected total.
        self.assertEqual(report["metrics"]["mae"],sum(sum(r["expected_scores"].values()) for r in self.r)/len(self.r))
        self.assertEqual(report["approval"],"not_assessed")
    def test_no_overwrite(self):
        self.execute()
        with self.assertRaises(ValueError):
            self.execute()
    def test_error_coverage(self):
        self.client.complete=lambda *args: {}
        self.assertEqual(self.execute()["metrics"]["coverage"],0)
    def test_validation_rejects_draft(self):
        with self.assertRaises(ValueError):
            self.execute("validation")
