"""Translate incident-specific worksheets to the public schema."""
from pathlib import Path
import re,random
from .incident_review import *
from .build_review import add,prefix
def read_cases(name):
 for ln in Path(__file__).with_name(name+'_cases.psv').read_text().splitlines():
  if not ln or ln.startswith('#'):continue
  k,src,*rest=ln.split('|');skill=k.replace('.','-K00')
  pfx='XPL'if k.startswith('EX')else 'XDM'if k.startswith('X')else'REL'if k.startswith('R')else prefix(k)
  yield skill,pfx,src.split(),rest

def fields(out):
 for j,(skill,pfx,src,(claim,context,yes,no,basis,verify)) in enumerate(read_cases('field')):
  for arm in (0,1):
   signal=(yes if arm else no).lstrip('?')
   result='confirmed'if arm else 'insufficient'if no.startswith('?')else'refuted'
   verdict={'confirmed':'인계 내용이 기록과 일치합니다.','refuted':'인계 내용이 기록과 모순됩니다.','insufficient':'현재 기록으로는 인계 내용을 확정할 수 없습니다.'}[result]
   q=['담당자가 “{}”라고 보고했습니다.','야간 인계 메모에 “{}”라고 적혀 있습니다.','검토할 주장은 “{}”입니다.','자동 요약에 “{}”라고 표시됩니다.'][j%4].format(claim)
   q+=' 이 설명이 타당한지 검토하십시오. 결정을 좌우한 필드와 해석 기준, 판단의 한계 및 추가 확인 자료를 적으십시오.'
   log=[context,signal];ids=[1,2]
   fact='판단에 사용한 관측값은 `'+signal+'`입니다.'
   tests=[(3,verdict[:-1]+' 3점',verdict,ids,basis,src),
    (2,signal+'에서 결정적 값 식별 2점',fact,[2],'이 관측을 인계 메모의 주장과 비교합니다. '+basis,src),
    (3,basis.replace('하면','할 경우').rstrip('.')+' 3점',basis,ids,f'확보된 기록 {signal}에 대한 해석 범위를 정합니다.',src),
    (2,verify.replace('하면','할 경우').rstrip('.')+' 2점',verify,ids,'제시된 기록의 범위에서 확인되지 않는 사실을 별도 원본으로 검증합니다. '+basis,src)]
   trap='인계 내용이 기록과 모순됩니다.' if arm else '인계 내용이 사실로 확인됩니다.'
   add(out,pfx,skill.split('-')[0],301+2*j+arm,f'OBS2-{j+1:02}',skill,'EL2',result,q,log,tests,trap,basis+' 조사 원본은 '+signal+'입니다.',None,src)

def feeds(out):
 for j,(skill,pfx,src,rs)in enumerate(read_cases('feed')):
  stream,scope,alt,good,bad,target,basis,verify=rs
  r=random.Random(37160+j)
  units=['GW','SRV','VDI','WK','NODE','APP']
  keys=newset(r,'r',r.randint(12,16))
  cases=[(scope,good)]*r.randint(1,3)+[(scope,bad),(alt,good),(alt,bad)]
  while len(cases)<len(keys)-1:cases.append(r.choice([(scope,bad),(alt,good),(alt,bad),(scope,good)]))
  cases.insert(r.randrange(len(keys)),None)
  stamps=sorted(r.sample(range(10,2600),len(keys)))
  attrs=[f'{clock(t)}Z ref={x}' for t,x in zip(stamps,keys)]
  if j%3==1:attrs=[f'ref={x} ts=2026-11-18T{clock(t)}Z'for t,x in zip(stamps,keys)]
  for arm in (0,1):
   entries=[x if x else (scope,good if arm else bad)for x in cases]
   if j%3==2:
    lines=[js(ref=k,time=clock(t)+'Z',**dict(part.split('=',1) for part in (a+' '+b).split()))for k,t,(a,b)in zip(keys,stamps,entries)]
   else:lines=[f'{tag} {a} {b}'for tag,(a,b)in zip(attrs,entries)]
   selected=[k for k,x in zip(keys,entries) if x==(scope,good)]
   excluded=[k for k,x in zip(keys,entries)if x==(scope,bad)]
   out_scope=[k for k,x in zip(keys,entries)if x==(alt,good)]
   valid=labels(selected)
   dec=f'조사 범위에서 조건을 충족하는 기록은 {valid}입니다.'
   obs=f'{scope} 범위에서 {good} 조건을 확인했습니다. {labels(excluded)}에서는 {bad} 값이 관측됩니다.'
   rival=f'{labels(out_scope)}도 {good} 조건을 충족하지만 {alt} 범위에 속합니다.'
   q=f'{stream}에서 {scope} 범위에 한정해 다음 대상을 추리십시오.\n{target}\n해당 ref 목록과 판단 근거를 제시하십시오. 범위 안에서 결과만 다른 행, 결과는 같지만 범위가 다른 행도 각각 ref로 구별하고, 이 자료의 한계를 보완할 확인 방법을 적으십시오.'
   lead=[f'{stream}에 다음 조사 조건을 적용하십시오.',f'다음에 해당하는 기록을 {stream}에서 찾으십시오.',f'인계할 사건 목록을 {stream}에서 선별하십시오.',f'검토 범위는 {stream}의 {scope}입니다.']
   q=q.replace(f'{stream}에서 {scope} 범위에 한정해 다음 대상을 추리십시오.\n{target}',lead[j%4]+('' if j%4==3 else f' 범위는 {scope}입니다.')+'\n'+target)
   loc=list(range(1,len(lines)+1));both=[i+1 for i,x in enumerate(entries)if x[0]==scope]
   tests=[(3,valid+' 누락 없이 제시 2점, 다른 ref 미포함 1점',dec,both,basis,src),
     (3,good+' 관측 1점, 동일 범위 반례 '+labels(excluded)+' 1점, '+bad+' 차이 1점',obs,both,basis,src),
     (2,labels(out_scope)+' 구분 1점, '+alt+' 제외 근거 1점',rival+' '+basis,loc,'대상 범위를 넘어 동일 조건만 찾으면 다른 원본을 포함합니다. '+obs,src),
     (2,verify.rstrip('.').replace('하면','할 경우')+' 2점',verify,loc,basis+' 주어진 센서의 가시성에 한계가 있습니다.',src)]
   trap=out_scope[0]+' 기록도 '+scope+' 범위 안에 있으므로 포함합니다.'
   add(out,pfx,skill.split('-')[0],401+2*j+arm,f'LOG-{j+1:02}',skill,'EL3','mixed',q,lines,tests,trap,basis+' '+rival,None,src)

def cross(out):
 for j,(skill,pfx,src,rs)in enumerate(read_cases('cross')):
  stream,target,cond,other,good,bad,basis,action,verify=rs
  what,feed1,feed2=stream.split('/')
  src=list(dict.fromkeys(src+['CSF-CORR','LOG-INTERACTION']))
  for arm in (0,1):
   r=random.Random(5092+j*317)
   lane=r.choice([['sel','pus'],['a1','b1'],['east','west']])
   link=r.choice(['trace','ref','ticket_id','correlation'])
   count=r.choice([10,12,14])
   names=newset(r,r.choice(['m','id','k','t','s'])+'-',count)
   ids=r.sample(range(2001,9930),count//2)
   positions=[(1,1),(1,0),(0,1),(0,0),(1,-1),(1,arm)]
   while len(positions)<count:positions.append(r.choice([(1,0),(1,1),(0,1),(0,0),(1,-1)]))
   r.shuffle(positions)
   first=[];last=[];reasons=[];by={'yes':[],'no':[],'unknown':[]}
   for i,(a,b)in enumerate(positions):
    unit=names[i];node=lane[i%2];ref=ids[i//2]
    k=r.randrange(480,3000)
    v=cond if a else other;event=good if b==1 else bad if b==0 else 'details=?'
    first.append(f'{clock(k)}Z node={node} {link}={ref} subject={unit} {v}')
    last.append(f'{clock(k+r.randrange(1,230))}Z node={node} {link}={ref} {event}')
    result='no'if not a or b==0 else 'unknown'if b<0 else 'yes'
    by[result].append(unit)
    reasons.append((unit,node,ref,v,event,{'yes':'확인','no':'제외','unknown':'보류'}[result]))
   log=[f'[{feed1}]',*sorted(first),f'[{feed2}]',*sorted(last)]
   q=f'교대 근무 중 {what} 단위로 확인할 사항은 다음과 같습니다.\n{target}\n두 원장에서 {link} 값은 같은 처리 노드 안에서만 고유합니다. subject는 조사 대상이고 details=?는 상세 결과 유실입니다. 시각은 수집 시각이며 두 자료는 같은 작업에 대한 것입니다. 이외 누락은 없습니다.\n대상별로 확인, 보류, 제외를 구분하고 연결한 두 기록의 식별자와 판단 이유를 적으십시오. 반례를 짚고 보류를 해소할 원본, 우선 조치와 검증 방법도 인계하십시오.'
   lead=[f'다음 {what} 목록을 교대자에게 인계해야 합니다.',f'두 시스템을 대조해 아래 조사 대상의 범위를 확정하십시오.',f'현재 조사 범위는 다음 조건에 해당하는 {what}입니다.',f'담당 부서가 다음 사례의 식별자와 근거를 요청했습니다.',f'초동 보고에 포함할 {what} 목록을 검토하십시오.']
   q=q.replace(f'교대 근무 중 {what} 단위로 확인할 사항은 다음과 같습니다.',lead[j%len(lead)])
   dec='확인 대상은 '+labels(by['yes'])+'입니다. 보류는 '+labels(by['unknown'])+'이며 제외 대상은 '+labels(by['no'])+'입니다.'
   table=['| 대상 | 노드와 번호 | '+feed1+' | '+feed2+' | 판정 |','|---|---|---|---|---|']
   for unit,node,ref,v,event,res in sorted(reasons):
    table.append(f'| {unit} | {node}/{ref} | {v} | {event} | {res} |')
   why=f'{cond} 조건과 {good} 결과를 모두 확인합니다. {other} 또는 {bad} 기록은 해당하지 않습니다. '+basis
   check=f'{labels(by["unknown"])} 대상의 {feed2} 원본에서 {good} 여부를 복원해야 합니다.'
   loc=[n+1 for n,s in enumerate(log)if not s.startswith('[')]
   take='CSF-RECORD'if skill.startswith('R')else'CSF-PRIO'
   sources=list(dict.fromkeys(src+[take]))
   grade=lambda text:text.replace('하면','할 경우').rstrip('.')
   tests=[(3,'확인 '+labels(by['yes'])+' 1점, 보류 '+labels(by['unknown'])+' 1점, 제외 '+labels(by['no'])+' 1점',dec,loc,why,src),
    (3,f'노드와 {link} 결합 1점, 대상별 {feed1} 근거 1점, 대상별 {feed2} 근거 1점','\n'.join(table),loc,'노드마다 식별자가 반복되므로 양쪽의 노드까지 비교한 뒤 주체를 식별합니다. '+basis,src),
    (1,f'반례에서 {other} 또는 {bad}로 제외한 근거 1점',why,loc,'조건 하나만 충족하는 사례로 조사 범위가 넓어지지 않도록 주의합니다. '+basis,src),
    (1,grade(check)+' 1점',check,loc,'두 번째 원장에 상세 값이 없어서 '+good+' 조건을 확인할 수 없습니다.',src),
    (2,grade(action)+' 1점, '+grade(verify)+' 1점',action+' '+verify,loc,why+' 확인된 접점에 우선순위를 둡니다.',[take,*src[:1]])]
   trap=by['unknown'][0]+' 건은 '+good+' 결과가 명백하므로 확인으로 처리합니다.'
   add(out,pfx,skill.split('-')[0],601+2*j+arm,f'JOIN-{j+1:02}',skill,'EL4','mixed',q,log,tests,trap,why+' '+check,action+' '+verify,sources)
