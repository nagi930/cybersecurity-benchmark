"""Twentieth-batch scenarios and the facts that their answers state."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from cyberbench.dataset_cli import load_records

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scenarios.practical_20 import build

class PracticalBatch20Tests(unittest.TestCase):
    def setUp(self):
        self.built=build()
        self.q={r["item_id"]:r for r in load_records(ROOT/"dataset/pilot/questions.jsonl")}
        self.a={r["item_id"]:r["reference_answer"] for r in load_records(ROOT/"dataset/pilot/answers.jsonl")}
    def test_published_text_is_generated_text(self):
        for item,(text,_) in self.built.items():
            self.assertEqual(self.q[item]["scenario"],text,item)
    def test_visible_process_count(self):
        facts=self.built["XPL-EX01-002"][1]
        self.assertIn(f"{facts['hidden']}개",self.a["XPL-EX01-002"])
        self.assertIn(f"약 {100-facts['pct']:.0f}%",self.a["XPL-EX01-002"])
    @unittest.skipUnless(shutil.which("bash"),"bash is required")
    def test_argument_boundary(self):
        """The same text is one file name for ls and two commands for bash -c (harmless commands used here)."""
        with tempfile.TemporaryDirectory() as folder:
            text=f"{folder}; echo second"
            direct=subprocess.run(["ls","-la",text],capture_output=True,text=True)
            shell=subprocess.run(["bash","-c","ls -la "+text],capture_output=True,text=True)
        self.assertNotEqual(direct.returncode,0)
        self.assertNotIn("second",direct.stdout.splitlines())
        self.assertEqual(shell.returncode,0)
        self.assertIn("second",shell.stdout.splitlines())

if __name__=="__main__":
    unittest.main()
