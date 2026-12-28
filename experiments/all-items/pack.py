"""Reconstruct exactly what was sent to the two targets, without reference material."""
from pathlib import Path
from collections import defaultdict,Counter
import hashlib,random,json,sys
here=Path(__file__).resolve().parent
root=here.parents[1]
data=root/'dataset/pilot'
first=here.parent/'incident-review'
def read(f):return [json.loads(l)for l in f.read_text().splitlines()if l]
def fmt(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def digest(s):return hashlib.sha256(s.encode()if type(s)==str else s).hexdigest()
def save(p,rows):p.write_text(''.join(fmt(x)+'\n'for x in rows))
qs=read(data/'questions.jsonl')
items={r['item_id']:r for r in qs}
hard=set(json.loads((data/'hard_items.json').read_text()))
prompts={k:(first/'prompts'/f'v{v}.txt').read_text()for k,v in [('a','3.1'),('b','3.2')]}
models={'s':'gpt-6.2-sol','l':'gpt-6-luna'}
def arrange():
 rng=random.Random(427121)
 parts=[[]for _ in range(20)]
 groups=defaultdict(list)
 for q in qs:
  if q['item_id']not in hard:groups[q['item_family_id']].append(q['item_id'])
 families=list(groups.values());rng.shuffle(families)
 sizes=[0]*len(parts)
 for family in sorted(families,key=len,reverse=True):
  rng.shuffle(family);choices=list(range(len(parts)));rng.shuffle(choices)
  choices.sort(key=lambda i:(len(parts[i]),sizes[i]))
  for k,n in zip(family,choices):
   parts[n].append(k);sizes[n]+=len(items[k]['scenario'])+len(items[k]['question'])
 for p in parts:
  rng.shuffle(p)
  assert len(p)==len(set(items[k]['item_family_id'] for k in p))==45
 return parts
def packet(p,v):
 s=prompts[v]+'\n\n각 사례를 독립적으로 분석하세요. 답변은 각 사례의 제목(예: === K01 ===)으로 구별하고 사례별 450자 안팎으로 작성하세요. 외부 검색, 계산기와 코드 실행은 사용하지 마세요.\n'
 for i,k in enumerate(p,1):
  q=items[k];s+=f"\n=== K{i:02} ===\n{q['question']}\n{q['scenario']}\n"
 return s
if __name__=='__main__':
 dest=Path(sys.argv[1])
 parts=arrange()
 for n,p in enumerate(parts):
  for v in prompts:(dest/f'{v}{n:02}').write_text(packet(p,v))
 print([len(packet(p,'a'))for p in parts])
