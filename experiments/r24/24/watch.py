"""Local opt-in check. Never starts a background daemon on import or in preview mode."""
from pathlib import Path
import sys,time,json,argparse,hashlib,os
P=Path(__file__).resolve().parents[1]
for d in ('src','15','17'):sys.path.insert(0,str(P/d))
from common import load,read,rows,sha,write
from grade import row,summary,Q
from run_local import check,infer
from retrieval import names
from route import lookup
from check_answer import review
def make_jobs(config):
 if set(config)!={'model','revision'}or any(not isinstance(x,str)or not x.strip()for x in config.values()):raise ValueError('model and checkpoint revision needed')
 prompt=(P/'11/v3.2.txt').read_text()
 cards=rows('16/cards.jsonl')
 if len(cards)!=72 or len({c['id']for c in cards})!=72:raise ValueError('knowledge inventory changed, review policy mapping')
 jobs=[]
 for question in Q.values():
  ids,ok=lookup(names(question))
  if not ok or set(ids)!={'E'+str(question['k']),'O'+str(question['j'])}:raise ValueError('blocked retrieval')
  pool=[x for x in cards if x['unit']in ids]
  if len(pool)!=8:raise ValueError('incomplete knowledge')
  context='\n'.join('['+x['id']+'] '+x['title']+' '+x['text'] for x in pool)
  payload=(P/'07/format.txt').read_text()+'\n개별 사례의 규정이 우선이다.\n'+context+'\n'+question['id']+' '+question['question']
  jobs.append(dict(id=question['id'],messages=[dict(role='system',content=prompt),dict(role='user',content=payload)]))
 return jobs
def hash_job(config,jobs):
 return sha(json.dumps([config,jobs],sort_keys=True,ensure_ascii=False).encode())
def compare(a,b):
 if not a:return 'baseline_only'
 return 'review' if any(b[k]<a[k]for k in ('total','decision','valid'))or any(b[k]>a[k]for k in ('overclaim','false_close','unneeded_hold','review'))else 'no_regression_observed'
def once(config,state,base,run):
 frozen=['07/format.txt','07/key.json','07/questions.jsonl','07/policies.json']
 for line in (P/'frozen.sha256').read_text().splitlines():
  d,f=line.split('  ')
  if f in frozen and sha((P/f).read_bytes())!=d:raise ValueError('benchmark changed, need new baseline')
 jobs=make_jobs(config)
 signature=hash_job(config,jobs);latest=state/'latest.json'
 prev=json.loads(latest.read_text())if latest.exists()else{}
 if prev.get('signature')==signature:print('Unchanged',signature);return
 print('New inputs',signature,'sample',len(jobs),flush=True)
 if not run:print('Preview only, no inference');return
 check(base,config['model'])
 state.mkdir(exist_ok=True,parents=True)
 folder=state/(signature[:14]+'-'+str(time.time_ns()));folder.mkdir(exist_ok=False)
 scores=[]
 with (folder/'raw.jsonl').open('x')as f:
  for job in jobs:
   result=infer(base,config['model'],job['messages'],1024);i=job['id']
   line=result['text'].strip()
   result.update(id=i);f.write(json.dumps(result,ensure_ascii=False)+'\n');f.flush()
   scores.append(row(i,line,flags=','.join(review(Q[i],line)),elapsed=result['elapsed']))
 assert len(scores)==100
 s=summary(scores);s.update(review=sum(bool(r['flags'])for r in scores))
 marker=dict(config=config,signature=signature,previous=prev.get('signature'),summary=s,status=compare(prev.get('summary'),s))
 write(folder.resolve()/'details.csv',scores)
 (folder/'summary.json').write_text(json.dumps(marker,indent=2))
 tmp=folder/'new.json';tmp.write_text(json.dumps(marker,indent=2));os.replace(tmp,latest)
 print(marker['status'])
if __name__=='__main__':
 import subprocess
 p=argparse.ArgumentParser()
 p.add_argument('--config',type=Path,default=P/'24/config.example.json')
 p.add_argument('--state',type=Path,default=P/'local_runs');p.add_argument('--base',default='http://127.0.0.1:8000/v1')
 p.add_argument('--run',action='store_true');p.add_argument('--watch',action='store_true');p.add_argument('--interval',type=int,default=300)
 a=p.parse_args()
 if a.watch:
  if not a.run or a.interval<60:p.error('watch requires --run, at least 60s')
  while True:
   subprocess.run([sys.executable,'-B',str(Path(__file__).resolve()),'--config',str(a.config),'--state',str(a.state),'--base',a.base,'--run'],check=True)
   time.sleep(a.interval)
 else:
  c=json.loads(a.config.read_text())
  if a.run and c['revision']=='REPLACE_WITH_LOCAL_CHECKPOINT_ID':p.error('set the actual revision')
  once(c,a.state,a.base,a.run)
