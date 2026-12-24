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
    def test_operational_settings_do_not_block_resume(self):
        run(self.q,self.cfg,self.out,self.client)
        run(self.q,dict(self.cfg,base_url="http://other:1/v1",timeout=9,concurrency=3),self.out,self.client)
        self.assertEqual(self.client.calls,1)
    def test_limit_can_be_extended_but_items_cannot_change(self):
        run(self.q,self.cfg,self.out,self.client)
        more=self.q+[dict(item_id="q2",question="second")]
        run(more,self.cfg,self.out,self.client)
        self.assertEqual(self.client.calls,2)
        more[0]=dict(item_id="q",question="edited")
        with self.assertRaisesRegex(ValueError,"changed items: q"):
            run(more,self.cfg,self.out,self.client)
    def test_torn_line_is_recovered(self):
        p=run(self.q,dict(self.cfg,repeats=2),self.out,self.client)
        text=p.read_text()
        p.write_text(text[:-20])
        run(self.q,dict(self.cfg,repeats=2),self.out,self.client)
        rows=[json.loads(l) for l in p.read_text().splitlines()]
        self.assertEqual(sorted(r["repeat"] for r in rows),[0,1])
        self.assertTrue(p.with_name("responses.jsonl.torn").exists())
    def test_middle_corruption_is_an_error(self):
        p=run(self.q,self.cfg,self.out,self.client)
        p.write_text("{bad\n"+p.read_text())
        with self.assertRaisesRegex(ValueError,"corrupt record"):
            run(self.q,self.cfg,self.out,self.client)
    def test_truncated_not_repeated_but_error_is(self):
        self.client.complete=lambda *a: {"choices":[{"message":{"content":"x"},"finish_reason":"length"}]}
        run(self.q,self.cfg,self.out,self.client)
        self.assertEqual(len(run(self.q,self.cfg,self.out,self.client).read_text().splitlines()),1)
    def test_api_error_then_success(self):
        good=self.client.complete
        def fail(*args):
            raise ClientError("HTTP 503")
        self.client.complete=fail
        run(self.q,self.cfg,self.out,self.client)
        self.client.complete=good
        p=run(self.q,self.cfg,self.out,self.client)
        self.assertEqual([json.loads(l)["status"] for l in p.read_text().splitlines()],["api_error","ok"])
    def test_malformed_response_and_context(self):
        self.client.complete=lambda *a: {"choices":[3]}
        self.assertIn("invalid_response",run(self.q,self.cfg,self.out/"a",self.client).read_text())
        def full(*args):
            raise ClientError("HTTP 400",context_exceeded=True)
        self.client.complete=full
        self.assertIn("context_exceeded",run(self.q,self.cfg,self.out/"b",self.client).read_text())
    def test_reasoning_removed(self):
        self.client.complete=lambda *a: {"choices":[{"message":{"content":"<think>a</think>final"},"finish_reason":"stop"}]}
        row=json.loads(run(self.q,self.cfg,self.out,self.client).read_text())
        self.assertEqual(row["answer"],"final")
        self.assertIn("<think>",str(row["raw"]))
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
