import unittest,tempfile,json
from train import records,encode,DATA
from compare import plans,score,ARMS,check
from pathlib import Path
from run_local import local
class Mock:
 def apply_chat_template(self,messages,add_generation_prompt,**kw):
  return [12,13]if add_generation_prompt else [12,13,14,15]
class Bad:
 def apply_chat_template(self,messages,add_generation_prompt,**kw):
  return [19]if add_generation_prompt else [1,12]
class Tests(unittest.TestCase):
 def test_input(self):
  r=records(DATA);self.assertEqual(len(r),54)
  self.assertEqual(encode(Mock(),r[0]['messages'])[1],[-100,-100,14,15])
  with self.assertRaises(ValueError):encode(Bad(),r[0]['messages'])
  with tempfile.TemporaryDirectory() as folder:
   f=Path(folder)/'bad.jsonl';f.write_text(json.dumps(dict(r[0],id='Z001')))
   with self.assertRaises(ValueError):records(f)
 def test_packets(self):
  z=plans();self.assertEqual(len(z),96)
  for i in range(0,96,4):
   a,b,c,d=z[i:i+4]
   self.assertEqual(a['messages'],b['messages']);self.assertEqual(c['messages'],d['messages'])
   self.assertNotEqual(a['messages'],c['messages'])
   self.assertFalse(any('key'in y for y in z))
 def test_empty_fixtures(self):
  inputs=[dict(id=j['id'],arm=j['arm'],model='fixture',text='',elapsed=0) for j in plans()]
  d,s=score(inputs);self.assertEqual(len(s),4)
  self.assertTrue(all(r['valid']==r['total']==0 for r in s))
  with self.assertRaises(AssertionError):score(inputs[:-1])
 def test_server(self):
  for base in ['https://invalid.example/v1','https://user@localhost/v1','http://localhost.invalid:8080']:
   with self.assertRaises(ValueError):local(base,'models')
if __name__=='__main__':unittest.main()
