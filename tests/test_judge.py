import json
import unittest
from cyberbench.judge import JudgeError,grade,grade_format,validate_grade,judge_messages

class JudgeTests(unittest.TestCase):
    def setUp(self):
        self.a=dict(reference_answer="reference",criteria=[dict(criterion_id="r",points=10,evidence_ids=["e"])],critical_errors=["unsupported conclusion"])
        self.g=dict(criteria=[dict(criterion_id="r",score=8,reason="partial")],critical_errors=[])
    def test_valid(self):
        self.assertEqual(validate_grade(self.g,self.a)["score"],8)
    def test_overflow(self):
        self.g["criteria"][0]["score"]=11
        with self.assertRaises(ValueError):
            validate_grade(self.g,self.a)
    def test_missing(self):
        self.g["criteria"]=[]
        with self.assertRaises(ValueError):
            validate_grade(self.g,self.a)
    def test_duplicate(self):
        self.g["criteria"]*=2
        with self.assertRaises(ValueError):
            validate_grade(self.g,self.a)
    def test_critical(self):
        self.g["critical_errors"]=["unsupported conclusion"]
        self.assertTrue(validate_grade(self.g,self.a)["critical_error"])
    def reply(self,text,finish="stop"):
        class Fake:
            def complete(fake,*args):
                return {"choices":[{"message":{"content":text},"finish_reason":finish}]}
        return grade(Fake(),"m",dict(question="q"),self.a,"c",[dict(evidence_id="e")])
    def test_critical_id(self):
        self.g["critical_errors"]=["CE1"]
        self.assertEqual(validate_grade(self.g,self.a)["detail"]["critical_errors"],["unsupported conclusion"])
        self.g["critical_errors"]=["CE1","unsupported conclusion"]
        with self.assertRaises(ValueError):
            validate_grade(self.g,self.a)
    def test_wrapped_json(self):
        text=json.dumps(self.g)
        for wrapped in (text,"```json\n"+text+"\n```","<think>{\"a\":1}</think>\nResult: "+text):
            self.assertEqual(self.reply(wrapped)["score"],8)
    def test_ambiguous_or_missing_json(self):
        other=dict(self.g,critical_errors=["CE1"])
        for text in (json.dumps(self.g)+json.dumps(other),"no json","[1]",""):
            with self.assertRaises(JudgeError) as caught:
                self.reply(text)
            self.assertIsNotNone(caught.exception.raw)
    def test_truncated(self):
        with self.assertRaisesRegex(JudgeError,"truncated"):
            self.reply(json.dumps(self.g),"length")
    def test_integral_float(self):
        self.g["criteria"][0]["score"]=8.0
        self.assertEqual(validate_grade(self.g,self.a)["score"],8)
        self.g["criteria"][0]["score"]=7.5
        with self.assertRaises(ValueError):
            validate_grade(self.g,self.a)
    def test_format_accepts_valid_grade(self):
        from jsonschema import Draft202012Validator
        schema=grade_format(self.a)["json_schema"]["schema"]
        Draft202012Validator.check_schema(schema)
        self.assertTrue(Draft202012Validator(schema).is_valid(self.g))
    def test_unknown_error(self):
        self.g["critical_errors"]=["invented"]
        with self.assertRaises(ValueError):
            validate_grade(self.g,self.a)
    def test_evidence_closure(self):
        m=judge_messages(dict(question="q"),self.a,"candidate",[dict(evidence_id="e",premise_ids=["p"]),dict(evidence_id="p",statement="premise"),dict(evidence_id="unused",statement="UNUSED_SECRET")])
        self.assertIn("premise",m[1]["content"])
        self.assertNotIn("UNUSED_SECRET",m[1]["content"])
