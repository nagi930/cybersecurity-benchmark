import unittest
from grade import *
from stability import normalize
class Checks(unittest.TestCase):
 def test_all(self):
  for i,k in KEY.items():self.assertEqual(row(i,i+' '+textkey(k))['points'],10)
 def test_blank(self):
  for i in KEY:self.assertEqual(row(i,'')['points'],0)
 def test_mismatch(self):
  for i,k in KEY.items():self.assertEqual(row(i,'ZZZ '+textkey(k))['valid'],0)
 def test_parts(self):
  for i,k in KEY.items():
   for j in range(10):
    q=k[:];q[j]=next(a for a in ['NP','NP','NP','01','01','HD','A-','CB','EK','YN'][j] if a!=k[j])
    self.assertEqual(row(i,i+' '+textkey(q))['points'],9)
 def test_spacing(self):
  self.assertIsNone(parse('X NP U 1 3 H C C E Y'))
  self.assertEqual(normalize('X NP U 1 3 H C C E Y'),'X NPU 1 3 H C C E Y')
 def test_format(self):
  for s in ['T100 PPY 1 3 H C C E Y','T100 PPP 1 3 H CA C E Y','T100 PNN 1 3 H C C E Y comments']:
   self.assertIsNone(parse(s))
if __name__=='__main__':unittest.main()
