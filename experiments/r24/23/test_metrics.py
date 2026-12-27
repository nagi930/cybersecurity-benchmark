import unittest,tempfile
from metrics import *
source=Path(__file__).with_name('fixture.csv')
class Tests(unittest.TestCase):
 def test_calc(self):
  z=stats(collect(source))
  self.assertEqual(z['ALL']['net_seconds'],0)
  self.assertEqual(z['ALL']['assisted']['edits_pct'],66.667)
  self.assertIsNone(z['EDR']['manual']['unneeded_review_pct'])
  self.assertEqual(z['WAF']['net_seconds'],15)
  self.assertEqual(z['EDR']['net_seconds'],-15)
  self.assertNotIn('R00000',json.dumps(z))
 def test_invalid(self):
  r=source.read_text()
  for s in [r+r.splitlines()[1],r.rsplit('\n',2)[0],r.replace('seconds','payload'),r.replace('50','NaN'),r.replace('TP,TP,REVIEW,1','TP,TP,REVIEW,0'),r.replace('WAF,manual','EDR,manual'),r.replace('50,TP','50,FP'),r.replace('R000001','name')]:
   with tempfile.TemporaryDirectory() as folder:
    p=Path(folder)/'bad.csv';p.write_text(s)
    with self.assertRaises(ValueError):collect(p)
if __name__=='__main__':unittest.main()
