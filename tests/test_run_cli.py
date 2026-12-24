import json
import tempfile
import unittest
from pathlib import Path
from cyberbench.run_cli import load_config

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
    def test_invalid_repeats(self):
        self.cfg["repeats"]=0
        with self.assertRaises(ValueError):
            self.check()
