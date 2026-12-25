import json
import tempfile
import unittest
from pathlib import Path
from cyberbench.control import write_control
from cyberbench.run_cli import load_config, select

class SelectionTests(unittest.TestCase):
    def test_discrimination_items(self):
        pilot=Path(__file__).resolve().parents[1]/"dataset/pilot"
        questions=[json.loads(l) for l in (pilot/"questions.jsonl").read_text(encoding="utf-8").splitlines()]
        chosen=select(questions,pilot/"discrimination_items.json")
        self.assertEqual(len(chosen),30)
        self.assertEqual(len({q["competency_id"].split("-")[0] for q in chosen}),30)
        design={json.loads(l)["item_id"]:json.loads(l)["verdict"] for l in (pilot/"item_design.jsonl").read_text(encoding="utf-8").splitlines()}
        self.assertEqual({design[q["item_id"]] for q in chosen},{"concept","confirmed","refuted","mixed","insufficient"})
        self.assertEqual({q["level"] for q in chosen},{"EL1","EL2","EL3","EL4","EL5"})
        with tempfile.TemporaryDirectory() as tmp:
            path=write_control(chosen,"hedge",tmp)
            self.assertEqual(len(path.read_text(encoding="utf-8").splitlines()),30)
            with self.assertRaises(FileExistsError):
                write_control(chosen,"hedge",tmp)
    def test_unknown_item(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"items.json"
            path.write_text('["missing"]')
            with self.assertRaisesRegex(ValueError,"unknown items"):
                select([dict(item_id="q")],path)

class ConfigTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"config.json"
        self.cfg=dict(base_url="http://localhost:8000/v1",model="mock")
    def check(self):
        self.path.write_text(json.dumps(self.cfg))
        return load_config(self.path)
    def test_valid(self):
        self.assertEqual(self.check(),self.cfg)
    def test_secret_field(self):
        self.cfg["api_key"]="secret"
        with self.assertRaises(ValueError):
            self.check()
    def test_url_credentials(self):
        self.cfg["base_url"]="http://user:secret@localhost/v1"
        with self.assertRaises(ValueError):
            self.check()
    def test_new_fields(self):
        self.cfg.update(concurrency=4,max_retries=0,structured_output=True)
        self.assertEqual(self.check(),self.cfg)
        for bad in (dict(concurrency=0),dict(max_retries=-1),dict(structured_output="yes")):
            self.cfg.update(concurrency=4,max_retries=0,structured_output=True)
            self.cfg.update(bad)
            with self.assertRaises(ValueError):
                self.check()
    def test_examples(self):
        for path in (Path(__file__).resolve().parents[1]/"configs").glob("*.json"):
            load_config(path)
    def test_invalid_repeats(self):
        self.cfg["repeats"]=0
        with self.assertRaises(ValueError):
            self.check()
