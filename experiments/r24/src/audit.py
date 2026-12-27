from common import *
def possible(k,a,b,c):
 if k==0:return [x>c for x in range(a-b,a+b+1)]
 if k==1:return [x<=a<c for x in ([b]if b!=-1 else range(c+1))]
 if k==2:return [a-x>=c for x in range(b+1)]
 if k==3:return [a==b and x==1 for x in ([c] if c!=-1 else [0,1])]
 if k==4:return [a+x>=2 and y==0 for x in range(b+1)for y in ([c]if c!=-1 else [0,1])]
 if k==5:return [c==1]if a>b else [c==0]if b>a else [False,True]if c else [False]
 if k==6:return [100*x/b>=c for x in [a,a+1]]
 if k==7:return [0<x<=c for x in range(a-b,a+b+1)]
 if k==8:return [x==a and y==1 for x in ([b]if b!=-1 else [a,a+1])for y in ([c]if c!=-1 else [0,1])]
 if k==9:return [v==(1,1,0)for v in itertools.product(*[[0,1]if z==-1 else[z] for z in (a,b,c)])]
def check_item(x):
 j=x['j'];R=x['records'];k=x['k']
 assert all(f"{i}({','.join(map(str,r[0]))})/{r[1]}/{r[2]}/{r[3]}" in x['question']for i,r in zip('ABC',R))
 L=[set(possible(k,*r[0]))for r in R]
 s=['P' if all(l)else 'N' if not any(l) else 'U' for l in L]
 bounds=[]
 for comb in itertools.product(*L):
  ids=set()
  for i,m in enumerate(comb):
   if m:ids.update(R[i][1])
  ids.discard(x['exclude']);bounds.append(len(ids))
 passed=[a>=x['K'] if j in (0,2,4,6)else a>x['K']for a in bounds]
 act='M'if all(passed)else 'H' if any(passed)else'D'
 spec=load('07/policies.json')['operation'][j]
 target='' if act=='D' else (['P','PU','P','P','PU','P','PU','PU'] if act=='M' else ['U','U','PU','PU','U','U','PU','PU'])[j]
 mask=''.join('ABC'[i]for i in range(3) if s[i]in target)
 urgent=sorted(mask,key=lambda y:R['ABC'.index(y)][2]if '기한'in spec[3]else -R['ABC'.index(y)][3])
 esc={'미결':'U'in s,'M만':act=='M','H만':act=='H','둘 이상':len(mask)>1}
 escalate=next(y for k,y in esc.items()if k in spec[4])
 return [*s,str(min(bounds)),str(max(bounds)),act,mask or '-',urgent[0]if urgent else'-','E'if escalate else'K','Y'if 'U'in s else'N']
def check():
 keys=load('07/key.json');q=rows('07/questions.jsonl')
 assert len(q)==len(keys)==len(set(x['question']for x in q))==100
 for x in q:assert check_item(x)==keys[x['id']],x
 print('Independent enumeration 100/100')
def similarity(q,old):
 from sklearn.feature_extraction.text import TfidfVectorizer
 import numpy as np
 v=[norm(t)for i,t in old]+[norm(x['question'])for x in q]
 m=TfidfVectorizer(analyzer='char',ngram_range=(2,4),min_df=1,dtype=np.float32).fit_transform(v)
 d=(m[-len(q):]@m.T).toarray()
 for i,x in enumerate(q):
  r=d[i];j=int(r[:len(old)].argmax())
  match=max((float(r[len(old)+l]),y['id'])for l,y in enumerate(q)if x['family']!=y['family'])
  yield dict(id=x['id'],hash=sha(norm(x['question']).encode()),exact=norm(x['question'])in set(v[:len(old)]),previous=old[j][0],max_similarity=round(float(r[j]),4),cross_family=round(match[0],4),near_id=match[1])
if __name__=='__main__':
 check()
 previous={t['sha256']for t in read('history/previous_hashes.csv')}
 assert len(read('history/previous_hashes.csv'))==1064
 assert all(sha(norm(x['question']).encode())not in previous for x in rows('07/questions.jsonl'))
 print('No exact matches with prior 1064. Historical similarity matrix requires original strings.')
