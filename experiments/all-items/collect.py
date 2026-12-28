"""Validate submitted reports, link the existing 100 responses, and make blind grading packets."""
from pack import *
import re,itertools,csv,runpy
sys.path.insert(0,str(root/'src'))
from cyberbench.quality_checks import allowed_scores
from collections import Counter
from functools import lru_cache
versions={'a':'3.1','b':'3.2'}
arms=['sa','sb','la','lb']
keys=arrange()
rubrics={a['item_id']:a for a in read(data/'answers.jsonl')}
reverse={(models[x],versions[y]):x+y for x in models for y in versions}
def raw_sections(f,count):
 s=f.read_text()
 tags=list(re.finditer(r'(?m)^[ \t]*===\s*K(\d{2})\s*===[ \t]*$',s))
 assert tags and not s[:tags[0].start()].strip(),(f,'preamble')
 # Reports may be written in several chunks, out of order. The alias is authoritative.
 assert sorted(int(t[1]) for t in tags)==list(range(1,count+1)),(f,[t[1]for t in tags])
 submitted={}
 for i,t in enumerate(tags):
  a=s[t.end():tags[i+1].start() if i+1<count else len(s)].strip()
  assert len(a)>=2 and not re.search(r'<think>|</think>',a), (f,i,'empty or invalid')
  submitted[int(t[1])]=a
 for j in range(1,count+1):
  yield submitted[j]

def new_reports(raw,n):
 for arm in arms:
  name=arm+f'{n:02}'
  for j,(k,s)in enumerate(zip(keys[n],raw_sections(raw/name,len(keys[n])),strict=True),1):
   yield dict(item_id=k,packet=name,alias=f'K{j:02}',model=models[arm[0]],version=versions[arm[1]],response=s)
def linked():
 prev=read(first/'responses.jsonl')
 assert len(prev)==400 and {x['item_id']for x in prev}==hard
 return prev

def collect(raw):
 reports=[r for n in range(len(keys))for r in new_reports(raw,n)]
 assert len(reports)==3600
 for a in arms:
  subset=[r for r in reports if reverse[r['model'],r['version']]==a]
  save(here/f'responses_{a}.jsonl',subset)
 return reports+linked()

def all_reports():
 return [r for a in arms for r in read(here/f'responses_{a}.jsonl')]+linked()
def validate(reports):
 result={}
 for r in reports:
  a=reverse[r['model'],r['version']]
  k=r['item_id']
  assert (a,k)not in result
  if k not in hard:
   p=r['packet'];assert p[:2]==a and keys[int(p[2:])][int(r['alias'][1:])-1]==k
  assert r['response'].strip()
  result[a,k]=r['response']
 assert set(result)==set(itertools.product(arms,items))
 return result

def blind(k, repeat=False):
 a=arms.copy()
 random.Random(digest('blind-review-1/'+k)).shuffle(a)
 if repeat:
  shift=1+int(digest('repeat-position/'+k),16)%3
  a=a[shift:]+a[:shift]
 return a
def hard_checks():
 # Use the prior evaluator's set extraction for the explicit parts of the 100-item rubric.
 scorer=runpy.run_path(str(first/'score.py'))
 gold,groups,qs0=scorer['frozen']()
 points={}
 for r in linked():
  a=reverse[r['model'],r['version']];k=r['item_id']
  x=scorer['extract'](r['response'])
  g=gold[k];same={l:int(v==g[l]) for l,v in x.items()}
  known=[same['yes']+same['unknown']+same['no'],same['proof'],None,same['block'],None]
  points[a,k]=known
 return points
hard_parts=hard_checks()
def grade_tasks(case_keys,responses,include_details=True,repeat=False):
 text=[]
 for i,k in enumerate(case_keys,1):
  q=items[k];a=rubrics[k];desc=[]
  for j,c in enumerate(a['criteria'],1):
   allowed=''.join(str(val)for val in allowed_scores(c))
   desc.append(f"{j}[{allowed}] "+c['description'].replace('; 미충족 또는 모순 요소 0점.',''))
  text.append(f"\n=== {i:02} ===\n"+q['question'])
  if include_details:text+=[q['scenario'],'기준 답안\n'+a['reference_answer']]
  text+=desc+['CE'+str(j+1)+' '+err for j,err in enumerate(a['critical_errors'])]
  for tag,arm in zip('ABCD',blind(k,repeat)):
   prefix=''
   if (arm,k) in hard_parts:
    r1,r2,_,r4,_=hard_parts[arm,k]
    prefix=f' [R1={r1}, R2 증빙={r2} (설명 2점 별도), R4={r4}]'
   text.append(tag+prefix+'\n'+responses[arm,k])
 return '\n'.join(text)+'\n'
def repeat_ids(n):
 # Two cases from each batch, one per half. Selection is independent of scores.
 assert 30<=n<34
 result=[]
 for i in range(20) if n<32 else range(20,30):
  group=packs(i)
  mid=len(group)//2
  half=group[:mid] if n%2==0 else group[mid:]
  result.append(min(half,key=lambda k:digest('repeat-sample-v1/'+k)))
 return result

def packs(n):
 if n>=30:return repeat_ids(n)
 if n<20:return keys[n]
 assert 20<=n<30
 return [row['item_id']for row in linked()if row['packet']=='sa'+str(n-20)]
def local(raw,n):
 rr=list(new_reports(raw,n))if n<20 else linked()
 return {(reverse[r['model'],r['version']],r['item_id']):r['response'] for r in rr}

if __name__=='__main__':
 raw=Path(sys.argv[1])
 if len(sys.argv)==2:validate(collect(raw))
 else:
  for t in sys.argv[2:]:
   n=int(t);(raw.parent/'grade'/f'{n:02}').write_text(grade_tasks(packs(n),local(raw,n)))
