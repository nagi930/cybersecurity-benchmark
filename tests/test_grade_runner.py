import json
import tempfile
import unittest
from pathlib import Path
from cyberbench.grade_runner import grade_run

class Mock:
    def __init__(self):
        self.calls=0
    def complete(self,*args):
        self.calls+=1
        return {"choices":[{"message":{"content":json.dumps({"criteria":[{"criterion_id":"r","score":7,"reason":"partial"}],"critical_errors":[]})},"finish_reason":"stop"}]}

class GradeRunnerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.q=[dict(item_id="q",question="fixture")]
        self.a=[dict(item_id="q",reference_answer="fixture",criteria=[dict(criterion_id="r",points=10,evidence_ids=["e"])],critical_errors=[])]
        self.e=[dict(evidence_id="e",statement="fixture")]
        self.r=[dict(item_id="q",repeat=0,status="ok",answer="candidate")]
        self.client=Mock()
    def run_grade(self):
        p=grade_run(self.client,"mock",self.q,self.a,self.e,self.r,Path(self.tmp.name))
        return [json.loads(line) for line in p.read_text().splitlines()]
    def test_score(self):
        self.assertEqual(self.run_grade()[0]["score"],7)
    def test_resume(self):
        self.run_grade()
        self.run_grade()
        self.assertEqual(self.client.calls,1)
    def test_target_failure(self):
        self.r[0]["status"]="truncated"
        self.assertEqual(self.run_grade()[0]["status"],"target_failed")
        self.assertEqual(self.client.calls,0)
    def test_bad_judge(self):
        self.client.complete=lambda *args: {}
        self.assertEqual(self.run_grade()[0]["status"],"judge_error")
    def test_identity(self):
        self.run_grade()
        self.r[0]["answer"]="changed"
        with self.assertRaises(ValueError):
            self.run_grade()
