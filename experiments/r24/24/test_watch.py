import tempfile,unittest,contextlib,io
from unittest.mock import patch
from watch import *
class Tests(unittest.TestCase):
 def test_mutations(self):
  cfg={'model':'test','revision':'test-1'}
  jobs=make_jobs(cfg);a=hash_job(cfg,jobs)
  self.assertNotEqual(a,hash_job(dict(cfg,revision='test-2'),jobs))
  jobs[0]['messages'][0]['content']+='x';self.assertNotEqual(a,hash_job(cfg,jobs))
  self.assertEqual(len(jobs),100)
 def test_markers(self):
  with tempfile.TemporaryDirectory()as folder, patch('watch.check')as probe,patch('watch.infer')as mock,contextlib.redirect_stdout(io.StringIO()):
   path=Path(folder);cfg={'model':'offline-fixture','revision':'test-1'}
   mock.side_effect=lambda *a,**k:dict(text='FIXTURE',elapsed=0)
   once(cfg,path,'',True);self.assertEqual(mock.call_count,100)
   once(cfg,path,'',True);self.assertEqual(mock.call_count,100)
   self.assertEqual(json.loads((path/'latest.json').read_text())['status'],'baseline_only')
   cfg['revision']='test-2';once(cfg,path,'',True);self.assertEqual(mock.call_count,200)
   mock.side_effect=OSError('interrupted')
   cfg['revision']='test-3'
   with self.assertRaises(OSError):once(cfg,path,'',True)
   self.assertEqual(json.loads((path/'latest.json').read_text())['config']['revision'],'test-2')
 def test_gate(self):
  a=dict(total=900,decision=90,valid=99,overclaim=2,false_close=0,unneeded_hold=3,review=1)
  self.assertEqual(compare(a,dict(a,total=910,false_close=1)),'review')
  self.assertEqual(compare(a,a),'no_regression_observed')
  self.assertEqual(compare(None,a),'baseline_only')
 def test_guard(self):
  for x in read('14/detail.csv'):
   if x['decision']=='0':self.assertTrue(review(Q[x['id']],x['output']))
   if x['points']=='10':self.assertFalse(review(Q[x['id']],x['output']))
if __name__=='__main__':unittest.main()
