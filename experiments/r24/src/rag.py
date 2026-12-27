from retrieval import *
def choose():
 pool=[v for v in Q.values() if v['arm']=='single']
 rng=random.Random(392720)
 best=[];mx=-1
 for _ in range(2400):
  take=sum([rng.sample([v for v in pool if KEY[v['id']][5]==label],4)for label in 'MHD'],[])
  n=len(set(t['k']for t in take))+len(set(t['j']for t in take))+len(set(t['area']for t in take))
  if n>mx:best=take;mx=n
 rng.shuffle(best)
 return best
def prepare():
 picked=choose()
 print([x['id']for x in picked])
 dump('18/ids.json',[x['id']for x in picked])
 rule=(P/'07/format.txt').read_text()
 sys0=(P/'11/v3.2.txt').read_text()
 relevant=list(dict.fromkeys(k for x in picked for k in search(names(x))))
 prefix='SYSTEM\n'+sys0+'\nUSER\n'+rule+'\n개별 사례의 조건이 우선이다. 자료가 제공되면 현행 규정만 참고한다.\n'
 data='\n'.join(z['id']+' '+z['question']for z in picked)
 for i,k in enumerate('ABCDEF'):
  context=show(relevant,i)if 0<i<5 else ''
  if k=='F':context='답변 전에 독립 검색 도구 python3 -B r24/17/search.py 에 규정명을 공백 포함한 따옴표 문자열들로 전달하여 근거를 조회하라. 여러 규정명은 한 번에 전달해도 된다. 필요한 근거가 부족하면 이름으로 재조회하라.'
  (P/'18/pack'/k).write_text(prefix+context+'\n'+data+'\n')
 print(len(relevant),len(set(x['area']for x in picked)))
if __name__=='__main__':prepare()
