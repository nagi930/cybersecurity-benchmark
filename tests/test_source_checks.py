import unittest
from cyberbench.source_checks import check_sources

class SourceTests(unittest.TestCase):
    def setUp(self):
        self.s=[dict(source_id="s",status="verified",rights_status="approved")]
        self.e=[dict(evidence_id="e",kind="direct_source",source_id="s")]
    def test_valid(self):
        self.assertEqual(check_sources(self.s,self.e,True),[])
    def test_missing(self):
        self.assertTrue(check_sources([],self.e))
    def test_rights(self):
        self.s[0]["rights_status"]="pending"
        self.assertTrue(check_sources(self.s,self.e,True))
    def test_duplicate(self):
        self.assertTrue(check_sources(self.s*2,self.e))
