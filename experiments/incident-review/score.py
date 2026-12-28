"""Score only explicit operational conclusions in submitted Korean handoffs."""
from pathlib import Path
from collections import Counter, defaultdict
import sys,re,random,json,csv,hashlib
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parents[1]))
from scenarios.build_review import advanced,packet_ids,packet,rows,fmt,data
labels={'yes':'확정','unknown':'보류','no':'제외','proof':'증빙','block':'차단'}
prompts={'a':'3.1','b':'3.2'}
models={'s':'gpt-6.2-sol','l':'gpt-6-luna'}
order=['sa','sb','la','lb']
def frozen():
 out=defaultdict(list)
 answers=advanced(out)
 questions=out['questions']
 groups=packet_ids(questions)
 digest=hashlib.sha256(fmt([answers,questions,groups]).encode()).hexdigest()
 assert digest=='20c21ef5ef53e68e472c43251402c42cc93450ba360f11e895006c1fe983c57a'
 assert [q for q in rows(data/'questions.jsonl') if q['item_id'] in answers]==questions
 assert list(answers)==json.loads((data/'hard_items.json').read_text())
 return answers,groups,{x['item_id']:x for x in questions}
def extract(report):
 result={}
 for k,label in labels.items():
  lines=[l.strip(' *-|') for l in report.splitlines() if re.match('^'+label+r'[* ]*[:：|]',l.strip(' *-|'))]
  if len(lines)!=1:raise ValueError((k,lines))
  s=lines[0][len(label):].strip(' *:：|-')
  s=s.replace('`','').strip()
  if not re.fullmatch(r'없음|(?:(?:[A-Za-z]+-\d+|EV\d+)[,\s]*)+',s):raise ValueError(s)
  result[k]=sorted(set(re.findall(r'[A-Za-z]+-\d+|EV\d+',s)))
 return result
def collect(raw):
 gold,groups,qs=frozen()
 results=[]
 for pair in order:
  for n,ids in enumerate(groups):
   name=pair+str(n);content=(raw/name).read_text()
   cases=re.findall(r'^=== (K\d\d) ===[ \t]*\n(.*?)(?=^=== K|\Z)',content,re.S|re.M)
   assert [a for a,s in cases]==[f'K{i:02}'for i in range(1,11)],name
   for k,(a,text) in zip(ids,cases):
    results.append(dict(item_id=k,packet=name,alias=a,model=models[pair[0]],version=prompts[pair[1]],response=text.strip()))
 (base/'responses.jsonl').write_text(''.join(fmt(x)+'\n'for x in results))
def csvout(path,table):
 with (base/path).open('w',encoding='utf-8-sig',newline='')as f:
  writer=csv.DictWriter(f,fieldnames=list(table[0]),lineterminator='\n')
  writer.writeheader();writer.writerows(table)
def stats(rows):
 return {k:sum(row[k]for row in rows)for k in ['exact','scope','proof','block','headings','with_headings','only_block']}
def interval(x):
 r=random.Random(1228)
 vals=sorted(sum(r.choices(x,k=50))for _ in range(10000))
 return vals[249],vals[9749]

def evaluate():
 gold,groups,qs=frozen()
 reports=rows(base/'responses.jsonl')
 table=[];outcomes=defaultdict(dict);batches=[]
 assert len(reports)==400
 for record in reports:
  key=record['item_id'];text=record['response'];name=record['packet']
  pair=name[:2];n=int(name[2]);alias=record['alias']
  assert record['version']==prompts[pair[1]] and record['model']==models[pair[0]]
  assert key==groups[n][int(alias[1:])-1] and key not in outcomes[pair]
  attempt=extract(text)
  mismatch=[k for k in labels if attempt[k]!=gold[key][k]]
  ok=not mismatch
  headings=re.findall(r'^## (.+?)\s*$',text,re.M)==['결론','판단 근거','판단의 한계','후속 조치']
  detail={f'{k}_missing':','.join(sorted(set(gold[key][k])-set(attempt[k])))for k in labels}
  detail.update({f'{k}_extra':','.join(sorted(set(attempt[k])-set(gold[key][k])))for k in labels})
  row=dict(item_id=key,family=qs[key]['item_family_id'],packet=name,alias=alias,
    model=record['model'],version=record['version'],exact=int(ok),scope=int(not set(mismatch)&{'yes','unknown','no'}),
    proof=int('proof'not in mismatch),block=int('block'not in mismatch),headings=int(headings),with_headings=int(ok and headings),only_block=int(mismatch==['block']),
    length=len(text),errors=','.join(mismatch),**detail)
  table.append(row);outcomes[pair][key]=row
 keys=list(gold)
 contrasts=list(zip(keys[::2],keys[1::2]))
 overall=[];domains=[];deltas=[]
 for pair in order:
  result=outcomes[pair]
  assert result.keys()==gold.keys()
  for n,group in enumerate(groups):
   blob=packet(qs,group,prompts[pair[1]]).encode()
   batches.append(dict(packet=pair+str(n),sha256=hashlib.sha256(blob).hexdigest(),ids=' '.join(group)))
  meta=dict(model=models[pair[0]],version=prompts[pair[1]])
  overall.append(dict(**meta,**stats(list(result.values())),both=sum(result[a]['exact']*result[b]['exact']for a,b in contrasts)))
  for skill in sorted({x['competency_id'] for x in qs.values()}):
   subset=[result[k] for k in keys if qs[k]['competency_id']==skill]
   domains.append(dict(**meta,skill=skill,n=len(subset),**stats(subset)))
 for m in models:
  change={k:outcomes[m+'b'][k]['exact']-outcomes[m+'a'][k]['exact'] for k in keys}
  low,high=interval([change[a]+change[b] for a,b in contrasts])
  deltas.append(dict(model=models[m],gained=list(change.values()).count(1),lost=list(change.values()).count(-1),delta_pp=sum(change.values()),ci_low=low,ci_high=high))
 csvout('detail.csv',table);csvout('by_skill.csv',domains);csvout('summary.csv',overall);csvout('paired.csv',deltas);csvout('packets.csv',batches)
 print(*overall,*deltas,sep='\n')
if __name__=='__main__':
 if len(sys.argv)==3 and sys.argv[1]=='--collect':collect(Path(sys.argv[2]))
 evaluate()
