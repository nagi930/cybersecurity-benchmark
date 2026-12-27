from common import *
def generate():
 tasks={x['id']:x for x in rows('20/tasks.jsonl')};gold=load('20/labels.json')
 verified=load('21/review.json')
 lookup={};audit=[];out=[]
 for f in sorted((P/'21/raw').iterdir()):
  assert sha(f.read_bytes())==verified['sha'][f.name]
  data=f.read_text().splitlines()
  assert len(data)==18
  model='Sol'if f.name[1]=='s'else'Luna'
  for line in data:
   i,ans,src,why=map(str.strip,line.split('|'))
   assert (i,model)not in lookup
   t=tasks[i]
   fact=ans==gold[i];ref=src==t['source'];form=bool(re.search('[가-힣]',why)and re.search(r'[0-9]',why))and len(why)<150
   evidence=(model+i) not in verified['reject']
   audit.append(dict(id=i,teacher=model,label=int(fact),reference=int(ref),format=int(form),review=int(evidence),answer=line,passed=int(fact and ref and form and evidence)))
   lookup[i,model]=audit[-1]
 assert len(audit)==2*len(tasks)==108
 for i,t in tasks.items():
  candidates=['Sol','Luna']if int(i[1:])%2 else['Luna','Sol']
  valid=[lookup[i,k]for k in candidates if lookup[i,k]['passed']]
  if not valid:continue
  chosen=valid[0];msgs=[{'role':'system','content':(P/'21/task.txt').read_text()},{'role':'user','content':i+' '+t['question']},{'role':'assistant','content':chosen['answer']}]
  out.append(dict(id=i,teacher=chosen['teacher'],source=t['source'],source_hash=t['source_hash'],family=t['family'],messages=msgs))
 winners={(x['id'],x['teacher'])for x in out}
 for a in audit:a.update(chosen=int((a['id'],a['teacher'])in winners))
 write('21/audit.csv',audit);lines('21/train.jsonl',out)
 print('passed',sum(x['passed']for x in audit),len(out),collections.Counter(x['teacher']for x in out))
if __name__=='__main__':generate()
