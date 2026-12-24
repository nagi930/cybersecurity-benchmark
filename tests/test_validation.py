import json
import tempfile
import unittest
from pathlib import Path
from cyberbench.validation import validate

class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "blueprint/competencies").mkdir(parents=True)
        self.topics = [{"topic_id":"C01"}]
        self.rows = [{"competency_id":"C01-K001","topic_id":"C01","title":"Example","status":"draft","source_review":"pending"}]

    def check(self, release=False):
        (self.root / "blueprint/taxonomy.json").write_text(json.dumps(self.topics), encoding="utf-8")
        (self.root / "blueprint/competencies/common.jsonl").write_text("\n".join(map(json.dumps,self.rows)), encoding="utf-8")
        return validate(self.root, release)

    def test_valid_draft(self):
        self.assertEqual(self.check(), [])

    def test_release_rejects_draft(self):
        self.assertTrue(self.check(True))

    def test_release_accepts_approved(self):
        self.rows[0].update(status="approved", source_review="verified")
        self.assertEqual(self.check(True), [])

    def test_duplicate(self):
        self.rows *= 2
        self.assertTrue(any("duplicate competency" in e for e in self.check()))

    def test_missing(self):
        self.topics.append({"topic_id":"C02"})
        self.assertIn("missing topic: C02", self.check())

    def test_unknown(self):
        self.rows[0]["topic_id"] = "C99"
        self.assertIn("unknown topic: C99", self.check())

    def test_empty(self):
        self.rows = []
        self.assertIn("empty blueprint", self.check())

    def test_empty_title(self):
        self.rows[0]["title"] = ""
        self.assertTrue(any("empty title" in e for e in self.check()))
