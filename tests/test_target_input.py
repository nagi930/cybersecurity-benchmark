import unittest
from cyberbench.target_input import target_messages

class TargetInputTests(unittest.TestCase):
    def test_allowlist(self):
        q=dict(question="Question text",scenario="Scenario text",item_id="SECRET_ID",competency_id="SECRET_COMPETENCY",item_family_id="SECRET_FAMILY",level="EL1",reference_answer="SECRET_ANSWER",criteria=["SECRET_RUBRIC"])
        messages=target_messages(q)
        self.assertIn("Question text",messages[1]["content"])
        self.assertIn("Scenario text",messages[1]["content"])
        self.assertNotIn("SECRET_",str(messages))
    def test_empty_scenario(self):
        self.assertEqual(target_messages(dict(question="Question text",scenario=""))[1]["content"],"Question:\nQuestion text")
