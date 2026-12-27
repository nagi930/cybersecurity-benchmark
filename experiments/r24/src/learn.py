from cases import *
from audit import possible,check_item
from grade import textkey
c1={v['unit']:v for v in rows('16/cards.jsonl') if v['level']==1}
def evidence(k,v):
 s=set(possible(k,*v));t={frozenset([True]):'P',frozenset([False]):'N',frozenset([True,False]):'U'}[frozenset(s)]
 assert classify(k,v)==t
 return t
def single():
 # Distinct observations where the value domain permits. Approval and status flags are finite.
 inputs=[
 [(42,3,37),(32,4,36),(66,5,61)],
 [(37,37,41),(57,53,57),(23,-1,24)],
 [(48,5,43),(16,1,18),(24,6,20)],
 [(61,61,1),(52,53,-1),(82,82,-1)],
 [(4,1,0),(5,1,1),(1,1,0)],
 [(15,19,0),(17,17,0),(12,12,1)],
 [(7,20,35),(5,20,32),(6,20,35)],
 [(8,3,11),(-4,4,9),(8,3,10)],
 [(66,66,1),(41,42,-1),(86,-1,1)],
 [(1,1,0),(-1,1,1),(-1,1,0)]]
 tasks=[];keys={};rng=random.Random(955)
 def add(unit,desc,code):
  card=c1[unit];qid='S%03d'%(len(tasks)+1)
  task=dict(id=qid,family='단일-'+unit,source=card['id'],source_hash=sha(card['text'].encode()),question=f"[{card['id']}] {card['title']}. {card['text']} {desc}")
  tasks.append(task);keys[qid]=code
 for k,vs in enumerate(inputs):
  rng.shuffle(vs)
  for v in vs:add('E'+str(k),f"단건 검토 값은 {','.join('미상(-1)' if a==-1 else str(a) for a in v)}. 행 상태를 판정하라.",evidence(k,v))
 assert collections.Counter(keys.values())=={'P':10,'N':10,'U':10}
 for j in range(8):
  cases=['M','H','D'];rng.shuffle(cases)
  for target in cases:
   goal=15+j;K=goal-j%2
   a,b={'M':(goal,goal+3),'H':(goal-2,goal),'D':(goal-5,goal-1)}[target]
   ok=[m>=K if j%2==0 else m>K for m in range(a,b+1)]
   assert ('M' if all(ok) else 'H' if any(ok) else 'D')==target
   add('O'+str(j),f"고유 대상 수는 {a}~{b}명, K={K}이다. 집계 판정만 결정하라.",target)
 rng.shuffle(tasks)
 lines('20/tasks.jsonl',tasks);dump('20/labels.json',keys)
def join_label(left,right):
 return 'N' if 'N'in (left,right)else 'P' if left==right=='P'else'U'
def double():
 # Independent rule composition with the original aggregation rule.
 rng=random.Random(3382);out=[];keys={};seen=set()
 for t in range(24):
  while True:
   k,l=sorted(rng.sample(range(10),2));j=t%8
   if (k,l,j)not in seen:seen.add((k,l,j));break
  for _ in range(5000):
   ex=rng.choice('123456789');K=rng.randrange(2,7)
   v=rng.sample(RULES[k][3],3);w=rng.sample(RULES[l][3],3)
   a=rng.sample(range(1,10),3);b=rng.sample(range(1,10),3)
   R=[];alt=[];state=[]
   for h in range(3):
    groupid=''.join(sorted(rng.sample('123456789',rng.randint(2,5))))
    suffix=[groupid,a[h],b[h]];R.append([[v[h],w[h]],*suffix])
    label=join_label(evidence(k,v[h]),evidence(l,w[h]));state.append(label)
    # An independent encoding as Boolean flags for the enumeration check.
    vals=list({ 'P':(1,1,0),'N':(0,1,0),'U':(1,-1,0)}[label])
    alt.append([vals,*suffix])
   # In derive, true/false observation encoded through an unrelated key rule.
   test=[[{'P':(3,3,1),'N':(3,4,1),'U':(3,3,-1)}[s],*r[1:]] for s,r in zip(state,R)]
   gold=derive(3,j,test,K,ex)
   if len(set(state))<2 or gold[5]!='MHD'[t%3]:continue
   assert check_item(render('z','조합',9,j,alt,K,ex))==gold
   for u,h in enumerate(R):
    poss=[a0 and b0 for a0 in possible(k,*h[0][0]) for b0 in possible(l,*h[0][1])]
    assert ('P'if all(poss)else'N'if not any(poss)else'U')==state[u]
   break
  else:raise ValueError(t)
  name='Z%03d'%(t+1);domain=['EDR','WAF','XDM','COM','OPS'][t%5]
  units=['E'+str(k),'E'+str(l),'O'+str(j)]
  context=' 그리고 '.join(c1[u]['title']for u in units)
  obs=' '.join(f"{z}({','.join(map(str,r[0][0]))}|{','.join(map(str,r[0][1]))})/{r[1]}/{r[2]}/{r[3]}"for z,r in zip('ABC',R))
  question=f"{domain} 복합 확인. 적용 규정은 {context}. {obs} 제외ID={ex}, K={K}. "
  # Each arm sees the primary rules. RAG adds concepts, decision guidance and procedures.
  question+=' '.join(c1[u]['title']+' '+c1[u]['text']for u in units)
  out.append(dict(id=name,area=domain,title='이중 조건 조합',family='조합-'+'-'.join(units),units=units,query=context,question=question));keys[name]=gold
 rng.shuffle(out)
 lines('20/final/questions.jsonl',out);dump('20/final/key.json',keys)
 (P/'20/final/rules.txt').write_text(FORM.replace('행(세 값)','행(첫 규정 세 값|둘째 규정 세 값)')+'\n각 행은 두 증거 규정을 모두 만족해야 한다. 두 규정의 미상 값은 서로 독립이다. 맨 뒤의 운영 규정으로 집계한다.')
def audit():
 datasets={'시험':rows('07/questions.jsonl'),'학습':rows('20/tasks.jsonl'),'최종':rows('20/final/questions.jsonl')}
 ids=set();hashes=set();families=set();out=[]
 for split,ds in datasets.items():
  new={t['family']for t in ds}
  assert not families&new
  families.update(new)
  for t in ds:
   h=sha(norm(t['question']).encode())
   assert t['id']not in ids and h not in hashes
   ids.add(t['id']);hashes.add(h)
   out.append(dict(split=split,id=t['id'],family=t['family'],normalized_hash=h))
  print(split,len(ds),len(new))
 write('20/split.csv',out)
if __name__=='__main__':
 single();double();audit()
