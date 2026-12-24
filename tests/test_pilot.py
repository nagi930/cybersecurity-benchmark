import unittest
from pathlib import Path
from cyberbench.dataset_cli import validate_bundle

ROOT=Path(__file__).resolve().parents[1]
PILOT=ROOT/"dataset/pilot"

class PilotTests(unittest.TestCase):
    def test_pilot_structure(self):
        self.assertEqual(validate_bundle(ROOT,*(PILOT/f"{name}.jsonl" for name in ("questions","answers","evidence","sources"))),[])
    def test_pilot_not_release(self):
        self.assertTrue(validate_bundle(ROOT,*(PILOT/f"{name}.jsonl" for name in ("questions","answers","evidence","sources")),True))
