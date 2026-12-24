import json
import tempfile
import unittest
from pathlib import Path
from cyberbench.dataset_cli import validate_bundle

ROOT=Path(__file__).resolve().parents[1]

class BundleTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)
        self.records=[
            [dict(item_id="fixture-q",competency_id="C01-K001",item_family_id="fixture",level="EL3",question="Synthetic fixture only",scenario="Observed value: A",status="draft")],
            [dict(item_id="fixture-q",reference_answer="A",criteria=[dict(criterion_id="r",description="Identify A",points=10,evidence_ids=["e"])],critical_errors=[],status="draft")],
            [dict(evidence_id="e",kind="scenario_fact",statement="Observed value: A",item_id="fixture-q",status="draft")],
            []
        ]
    def check(self,release=False):
        paths=[]
        for i,rows in enumerate(self.records):
            p=self.path/f"{i}.jsonl"
            p.write_text("\n".join(map(json.dumps,rows)),encoding="utf-8")
            paths.append(p)
        return validate_bundle(ROOT,*paths,release)
    def test_valid_draft_bundle(self):
        self.assertEqual(self.check(),[])
    def test_release_rejects_draft(self):
        self.assertTrue(self.check(True))
    def test_schema_before_cross_checks(self):
        del self.records[0][0]["question"]
        self.assertTrue(any("question" in e for e in self.check()))
    def test_missing_source(self):
        self.records[2][0]=dict(evidence_id="e",kind="direct_source",statement="fixture",source_id="s",locator="section",quote="fixture",status="draft")
        self.assertIn("unknown source: e/s",self.check())
    def test_invalid_source_date(self):
        self.records[3]=[dict(source_id="s",title="fixture",url="https://example.invalid",version="1",accessed_on="not-a-date",rights_status="pending",status="draft")]
        self.assertTrue(any("date" in e for e in self.check()))
