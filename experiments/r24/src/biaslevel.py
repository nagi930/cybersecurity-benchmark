from common import *
result=[]
for tag in 'pq':
 key=load('05/key'+tag+'.json');s=dict(line.split()for line in (P/'05'/(tag+'.txt')).read_text().splitlines()if line)
 assert len(s)==len(key)==60 and s.keys()==key.keys()
 base={i:s[k] for k,(i,y,z)in key.items() if z==0}
 for k,(i,y,z)in key.items():
  assert s[k]in '10'
  result.append(dict(judge=tag,probe=i,style=['기준','장문','인용체','역순','표'][z],expected=y,score=int(s[k]),changed=int(s[k]!=base[i]),error=int(int(s[k])!=y)))
write('05/variants.csv',result)
for g,v in group(result,'style').items():print(g,len(v),sum(r['changed']for r in v),sum(r['error']for r in v))
raw=read('history/items.csv')
prior={r['item_id']:r for r in read('history/prior.csv')if r['group']=='EL5'}
out=[]
for x in raw:
 if x['in_original']!='1':continue
 p=prior.get(x['item_id']);mean=(int(p['sol'])+int(p['luna']))/2 if p else float(x['mean']) if x['probe'] else ''
 source='v3.1'if p else 'v2/v3'if x['probe']else '미실측'
 action='추가 실측' if mean=='' else ('변별력 재검토' if mean>=9.75 else '난도 및 문구 검토'if mean<8 else '유지 후 반복')
 out.append(dict(item_id=x['item_id'],level=x['level'],area=x['area'],family=x['family'],criteria=x['fields'],combined=x['bundled'],source=source,mean=mean,recommend=action))
write('06/inventory.csv',out);assert len(out)==1000
codes=['단일 기록의 사실 식별','두 필드의 단위나 의미 구분','여러 기록을 연결해 하나의 결과 확인','서로 다른 설명을 비교하고 반증과 미확인 상태 구분','상충 자료와 관측 누락 속에서 영향 범위, 대응 우선순위 및 대안까지 판정']
summ=[]
for k,d in sorted(group(out,'level').items()):
 for source,s in group(d,'source').items():
  measured=source!='미실측'
  summ.append(dict(level=k,definition=codes[int(k[-1])-1],source=source,n=len(s),mean=avg(q['mean']for q in s) if measured else '',perfect=sum(q['mean']==10 for q in s) if measured else '',parts=avg(int(q['criteria'])for q in s)))
write('06/levels.csv',summ)
