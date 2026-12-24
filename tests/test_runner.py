import json
import tempfile
import unittest
from pathlib import Path
from cyberbench.runner import run
from cyberbench.client import ClientError

class Mock:
    def __init__(self):
        self.calls=0
    def complete(self,*args):
        self.calls+=1
        return {"choices":[{"message":{"content":"answer"},"finish_reason":"stop"}]}

class RunnerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.out=Path(self.tmp.name)
        self.q=[dict(item_id="q",question="question")]
        self.cfg=dict(base_url="http://localhost:8000/v1",model="mock")
        self.client=Mock()
    def test_resume(self):
        run(self.q,self.cfg,self.out,self.client)
        run(self.q,self.cfg,self.out,self.client)
        self.assertEqual(self.client.calls,1)
    def test_identity(self):
        run(self.q,self.cfg,self.out,self.client)
        with self.assertRaisesRegex(ValueError,"identity"):
            run(self.q,dict(self.cfg,model="other"),self.out,self.client)
    def test_repeat(self):
        p=run(self.q,dict(self.cfg,repeats=2),self.out,self.client)
        self.assertEqual(len(p.read_text().splitlines()),2)
    def test_truncated(self):
        self.client.complete=lambda *args: {"choices":[{"message":{"content":"partial"},"finish_reason":"length"}]}
        p=run(self.q,self.cfg,self.out,self.client)
        self.assertEqual(json.loads(p.read_text())["status"],"truncated")
    def test_error(self):
        def fail(*args):
            raise ClientError("HTTP 503")
        self.client.complete=fail
        p=run(self.q,self.cfg,self.out,self.client)
        self.assertEqual(json.loads(p.read_text())["status"],"api_error")
