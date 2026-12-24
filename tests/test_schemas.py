import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT=Path(__file__).resolve().parents[1]

class SchemaTests(unittest.TestCase):
    def validator(self,name):
        schema=json.loads((ROOT/"schemas"/f"{name}.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        return Draft202012Validator(schema)
    def test_all_schemas(self):
        for name in ("question","answer","evidence"):
            self.validator(name)
    def test_direct_source_requires_quote(self):
        self.assertFalse(self.validator("evidence").is_valid(dict(evidence_id="e",kind="direct_source",statement="x",status="draft")))
    def test_question_rejects_answer_field(self):
        row=dict(item_id="q",competency_id="c",item_family_id="f",level="EL1",question="?",scenario="",status="draft")
        self.assertTrue(self.validator("question").is_valid(row))
        row["reference_answer"]="x"
        self.assertFalse(self.validator("question").is_valid(row))
