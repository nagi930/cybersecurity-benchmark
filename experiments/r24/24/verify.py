"""Rebuild all reported scores and validate local fixtures in a discardable copy, without invoking any model."""
from pathlib import Path
import tempfile,sys,hashlib,subprocess,shutil,csv,json,os
P=Path(__file__).resolve().parents[1]
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def verify(folder,manifest):
 for line in (folder/manifest).read_text().splitlines():
  value,filename=line.split('  ')
  if digest(folder/filename)!=value:raise ValueError('changed: '+filename)
def main():
 if not __debug__:sys.exit('do not disable assertions')
 for m in ['frozen.sha256','20/fixed.sha256','files.sha256']:verify(P,m)
 print('Verified original inputs, responses and releases.')
 with tempfile.TemporaryDirectory()as tmp:
  folder=Path(tmp)/'r24'
  for line in (P/'files.sha256').read_text().splitlines():
   f=line.split('  ')[1]
   (folder/f).parent.mkdir(exist_ok=True,parents=True)
   shutil.copyfile(P/f,folder/f)
  shutil.copyfile(P/'files.sha256',folder/'files.sha256')
  def run(step,fail=False):
   x=subprocess.run([sys.executable,'-B',*step.split()],cwd=folder,text=True,capture_output=True)
   if (x.returncode==0)==fail:raise ValueError(step+' unexpected exit '+str(x.returncode)+' '+x.stdout[-400:]+' '+x.stderr[-600:])
   return x.stdout
  tasklist=['src/revise.py','src/agreement.py','src/partial.py','src/biaslevel.py','src/cases.py','src/audit.py','src/prompts.py','src/dev.py','src/grade.py 1','src/stability.py','src/extra.py','src/consistency.py','src/test_grades.py','15/run_local.py','src/knowledge.py','src/retrieval.py','17/route.py','src/rag.py','src/abscore.py 18','src/pollute.py','src/abscore.py 19','src/context_check.py','src/learn.py','src/teacher.py','src/distill.py','22/train.py','22/compare.py','22/test_pilot.py','23/test_metrics.py','24/check_answer.py','24/test_watch.py']
  for step in tasklist:run(step)
  verify(folder,'files.sha256')
  print('Exact regeneration and replay checks:',len(tasklist))
  # Test inputs in the copy only. Model-server access is off.
  base=run('24/watch.py')
  for path,k,v in [('11/v3.2.txt','한국어로','한국어로 간결히'),('16/cards.jsonl','기록의 중심초','기록의 중앙 시각'),('24/config.example.json','REPLACE_WITH_LOCAL_CHECKPOINT_ID','local-r2')]:
   f=folder/path;data=f.read_text();f.write_text(data.replace(k,v))
   if run('24/watch.py')==base:raise ValueError('mutation missed: '+path)
   f.write_text(data)
  f=folder/'07/key.json';f.write_bytes(f.read_bytes()+b' ')
  run('24/watch.py',True)
  print('Changes detected: prompt, knowledge, revision. Modified answer key refused.')
  print('Offline integrity OK. Live Gemma, SFT, real operational KPIs and deployed monitoring unverified.')
if __name__=='__main__':main()
