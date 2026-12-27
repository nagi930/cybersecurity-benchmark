"""Four arms. The input builder never receives stored labels. A real run needs explicit --run."""
from pathlib import Path
import sys,argparse,json
P=Path(__file__).resolve().parents[1]
for d in ('src','17','15'):sys.path.insert(0,str(P/d))
from common import rows,load,sha,write,group
from search import search,show
from run_local import check,infer
ARMS=('base','sft','rag','sft_rag')
def plans():
 examples=rows('20/final/questions.jsonl')
 for line in (P/'20/fixed.sha256').read_text().splitlines():
  digest,path=line.split('  ')
  if sha((P/path).read_bytes())!=digest:raise ValueError('data changed')
 rules=(P/'20/final/rules.txt').read_text()
 system=(P/'11/v3.2.txt').read_text()
 packets=[]
 for q in examples:
  picks=list(dict.fromkeys(search(label,1)[0]for label in q['query'].split(' 그리고 ')))
  if set(picks)!=set(q['units']):raise ValueError('retrieval failed, pause')
  for arm in ARMS:
   context=show(picks,4)if 'rag'in arm else ''
   user=rules+'\n'+context+'\n'+q['id']+' '+q['question']
   msg=[dict(role='system',content=system),dict(role='user',content=user)]
   packets.append(dict(id=q['id'],arm=arm,messages=msg,input_sha=sha(json.dumps(msg).encode())))
 assert len(packets)==96
 return packets
def score(records):
 import grade
 questions={q['id']:q for q in rows('20/final/questions.jsonl')};keys=load('20/final/key.json')
 assert len(records)==len({(r['arm'],r['id'])for r in records})==96
 assert all({x['id']for x in records if x['arm']==arm}==set(keys)for arm in ARMS)
 old=(grade.Q,grade.KEY);grade.Q,grade.KEY=questions,keys
 try:
  details=[grade.row(r['id'],r['text'].strip(),arm=r['arm'],model=r['model'],elapsed=r['elapsed'])for r in records]
 finally:grade.Q,grade.KEY=old
 summary=[]
 for arm,g in group(details,'arm').items():
  summary.append(dict(arm=arm,seconds=sum(t['elapsed']for t in g),**grade.summary(g)))
 return details,summary
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--base',default='http://127.0.0.1:8000/v1');p.add_argument('--adapter',default='http://127.0.0.1:8001/v1')
 p.add_argument('--base-id',default='google/gemma-4-26B-A4B-it');p.add_argument('--adapter-id',default='gemma4-26b-a4b-sft')
 p.add_argument('--run',action='store_true');p.add_argument('--check',action='store_true');p.add_argument('--out',type=Path)
 a=p.parse_args();jobs=plans()
 print('24 new cases x 4 arms =',len(jobs),'ready. No measured results in validation mode.')
 if not(a.run or a.check):return
 servers={'base':(a.base,a.base_id),'sft':(a.adapter,a.adapter_id)}
 if len(set(servers.values()))!=2:sys.exit('Base and adapter must differ')
 errors=[]
 for k,s in servers.items():
  try:check(*s)
  except (OSError,ValueError)as e:errors.append(k+' '+str(e)[:140])
 if errors:sys.exit('Unavailable: '+' / '.join(errors))
 if not a.run:return
 if not a.out:sys.exit('New output folder required')
 a.out.mkdir(exist_ok=False,parents=True)
 out=[]
 with (a.out/'responses.jsonl').open('x')as f:
  for job in jobs:
   srv=servers['sft'if 'sft'in job['arm']else'base']
   result=infer(*srv,job['messages'],limit=1024)
   result.update({k:v for k,v in job.items()if k!='messages'});out.append(result)
   f.write(json.dumps(result,ensure_ascii=False)+'\n');f.flush()
 details,summary=score(out)
 write(a.out.resolve()/'details.csv',details);write(a.out.resolve()/'summary.csv',summary)
if __name__=='__main__':main()
