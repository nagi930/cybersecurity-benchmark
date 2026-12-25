"""Seventh-batch scenarios and the facts that their answers state."""
import sys
import unittest
import xml.etree.ElementTree as ElementTree
from pathlib import Path
from xml.dom import minidom
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scenarios.practical_07 import CMP, DET, build

class PracticalBatch7Tests(unittest.TestCase):
    def setUp(self):
        self.built=build()
        self.q={r["item_id"]:r for r in load_records(ROOT/"dataset/pilot/questions.jsonl")}
        self.a={r["item_id"]:r["reference_answer"] for r in load_records(ROOT/"dataset/pilot/answers.jsonl")}
    def test_published_text_is_generated_text(self):
        for item,(text,_) in self.built.items():
            self.assertEqual(self.q[item]["scenario"],text,item)
    def test_two_xml_readers_disagree(self):
        text,facts=self.built["WAF-W06-002"]
        xml=text[text.index("<Response>"):text.index("</Response>")+len("</Response>")]
        self.assertEqual(ElementTree.fromstring(xml)[0][0].text,facts["idp"])
        self.assertEqual(minidom.parseString(xml).getElementsByTagName("NameID")[0].firstChild.data,facts["app"])
    def test_detection_table(self):
        f=self.built["WAF-W39-004"][1]
        self.assertEqual((f["block"],f["fp"],f["miss"]),(["d1","d3","d4","d5","d6"],["d3","d4","d6"],["d7"]))
        after={t:s-(5 if "941320" in rules else 0) for t,s,_,rules in DET}
        self.assertEqual([t for t,s in after.items() if s>=5],["d1","d5"])
    def test_product_rates(self):
        f=self.built["WAF-W39-005"][1]
        for name,row in CMP.items():
            total,blocked=(row["attack"][i]+row["normal"][i] for i in (0,1))
            self.assertAlmostEqual(100*blocked/total,f[name.lower()],2)
            self.assertAlmostEqual(100*row["attack"][1]/row["attack"][0],f["tpr"][name])
            self.assertAlmostEqual(100*row["normal"][1]/row["normal"][0],f["fpr"][name])
        for part in ("2.48%","10.8%","75%","90%","1.0%","10.0%"):
            self.assertIn(part,self.a["WAF-W39-005"])

if __name__=="__main__":
    unittest.main()
