from common import *
catalog={
'COM':('승인 기록 보존,공유 문서 열람,임시 접근 해제,이관 범위 확인,보관 매체 회수,감사 사본 폐기,토큰 사용 내역,동의 철회 반영,계정 복구,보안 담당자 위임,외부 공유 만료,삭제 요청 이행',3),
'WAF':('회원 정보 조회,주문 변경 반영,예약 취소 처리,세션 회수 확인,결제 상태 변경,개인화 캐시 반환,보고서 다운로드,첨부 접근 확인,인증 예외 요청,신규 경로 노출,검색 결과 반환,배치 요청 중복,웹훅 수신,게시글 수정,상담 권한 적용,주문 배송 변경,변환 파일 제공,로그인 세션 연장,데이터 내보내기,프록시 결과 인계',5),
'EDR':('단말 격리 적용,에이전트 복구,정비 예외 만료,이동식 매체 복사,외부 동기화,정책 적용 회수,비인가 실행 관측,사용자 세션 종료,보안 설정 변경,관리 단말 접근,문서 읽기,민감 자료 반출,백업 복원 완료,예약 작업 생성,업데이트 배포,메모리 수집 완료,공유 폴더 쓰기,원격 관리 승인,보호 정책 복구,서명 검토 통과,관리자 로그인,프로세스 연계,차단 목록 동기화,로컬 설정 복구',6),
'XDM':('메일에서 단말로 전달,단말과 저장소 연결,웹 요청과 DB 변경,컨테이너 원장 연결,모바일 세션 동기화,클라우드 역할 위임,백업망 접근 확인,중앙 로그 도착,호스트와 프록시 연결,배포 서버에서 단말로 인계,사내망과 외부 계약 계정 대응,단말과 IdP 세션 연결,파일 인계 완료,위탁사 수신 확인,인증과 업무 승인 연결,멀티 리전 전환',4),
'OPS':('운영 재개 승인,예외 승인 유효성,장애 중 승인 대행,시범 정책 확대,장기 미처리 이관,점검 종료 판단,복구 기록 인계,일시 예외 철회',2)}
# Each rule is a local, synthetic audit contract, not a product specification.
def tri(lo,hi):return 'P' if lo else 'N' if not hi else 'U'
def classify(k,v):
 a,b,c=v
 if k==0:return tri(a-b>c,a+b>c)
 if k==1:return tri(a>=b and a<c,a>=b and a<c) if b>=0 else ('N' if a>=c else 'U')
 if k==2:return tri(a-b>=c and c>0,a>=c and c>0)
 if k==3:return 'N'if a!=b or c==0 else 'U' if c==-1 else 'P'
 if k==4:return tri(a>=2 and c==0,a+b>=2 and c!=1)
 if k==5:return ('U' if c==1 else 'N') if a==b else ('P' if (a>b)==bool(c)else'N')
 if k==6:return tri(a*100>=b*c,(a+1)*100>=b*c)
 if k==7:return tri(a-b>0 and a+b<=c,a+b>0 and a-b<=c)
 if k==8:return tri(a==b and c>0,(a==b or b==-1) and c!=0)
 if k==9:return 'N'if a==0 or b==0 or c==1 else 'P' if a==b==1 and c==0 else 'U'
RULES=[
('시계 보정','기록의 중심초,양방향 오차초,마감초','마감보다 엄격히 늦은 사건이 대상이다. 실제 초는 중심±오차의 양 끝을 포함한다.',[(12,2,9),(9,2,11),(10,2,11),(11,2,9),(13,1,10),(6,3,9)]),
('효력 구간','접수분,승인 시작분,종료분','접수 시각이 시작 이상 종료 미만이어야 한다. 시작 −1은 미상으로 접수 시각 전후 모두 가능하다. 종료는 확정이다.',[(11,11,13),(11,10,11),(9,-1,12),(8,9,12),(15,12,16),(7,-1,7)]),
('중복 공제','보고 건수,최대 중복 수,기준 건수','서로 다른 건수가 기준 이상이면 대상이다. 실제 중복은 0부터 최대까지다.',[(9,2,7),(5,3,6),(7,2,6),(10,3,7),(6,2,6),(7,2,8)]),
('인계 연결','원본 키,수신 키,최종 상태','두 키가 같고 최종 상태가 1이어야 한다. 0은 취소, −1은 응답 공백이며 키 불일치는 언제나 제외한다.',[(11,11,1),(21,22,1),(19,19,-1),(23,23,0),(31,32,-1),(18,18,1)]),
('독립 확인','서로 다른 확인 수,대기 수,철회 표시','확인이 두 개 이상이며 철회가 없어야 한다. 대기는 각각 확인으로 바뀔 수 있다. 철회 1은 무조건 제외, 0은 없음, −1은 미상이다.',[(2,0,0),(3,0,1),(1,2,0),(0,1,-1),(3,0,-1),(2,2,0)]),
('정정 우선','원본 차수,정정 차수,원본 판정','더 큰 차수만 채택한다. 원본 판정은 1이면 대상, 0이면 제외다. 정정은 반드시 그 반대다. 차수가 같고 원본이 1이면 충돌 미결, 원본이 0이면 보수적으로 제외한다.',[(4,2,1),(6,7,1),(5,5,1),(8,8,0),(3,9,0),(7,3,0)]),
('비율 경계','확정 수,총 표본,기준 퍼센트','확정 외에 미결 1건이 총 표본 안에 있다. 최종 비율이 기준 이상이면 대상이다. 반올림하지 않는다.',[(3,12,25),(2,13,25),(2,12,25),(3,10,34),(4,13,30),(1,11,20)]),
('연결 지연','측정 지연초,양방향 오차초,허용 최대초','실제 지연은 측정±오차로 양 끝을 포함한다. 0초 초과이면서 허용 최대 이하여야 연결을 인정한다.',[(3,2,5),(1,1,3),(7,1,5),(-1,1,3),(4,2,5),(2,1,4)]),
('자산 귀속','등록 세대,관측 세대,저장 결과','세대가 일치하고 저장 결과가 1이어야 한다. 관측이나 결과 −1은 미상이다. 저장 0 또는 명확한 세대 불일치는 제외한다.',[(4,4,1),(7,8,1),(5,-1,1),(9,9,-1),(6,-1,0),(3,3,1)]),
('완료 증빙','서버 반영,원장 기록,취소','서버 반영과 원장 기록 모두 1이고 취소가 0이어야 한다. −1은 미상이다. 다른 값이 미상이어도 필수 조건 하나가 이미 어긋나면 제외한다.',[(1,1,0),(1,-1,1),(1,-1,0),(1,1,-1),(0,1,0),(-1,0,-1)])]
# Distinct business rules in 8 work queues.
OPS=[
('품질관리','고유 대상 수가 K 이상','M이면 P만, H이면 U만, D이면 없음','기한이 짧은 순','재확인 불가 시 미결이 있으면 이관, 없으면 현 상태 유지'),
('긴급검토','고유 대상 수가 K 초과','M이면 P와 U, H이면 U만, D이면 없음','위험도 높은 순','재확인 불가 시 M만 이관, 나머지는 현 상태 유지'),
('예외심사','고유 대상 수가 K 이상','M이면 P만, H이면 P와 U, D이면 없음','기한이 짧은 순','재확인 불가 시 조치 대상 행이 둘 이상이면 이관, 그 외 현 상태 유지'),
('연속관제','고유 대상 수가 K 초과','M이면 P만, H이면 P와 U, D이면 없음','위험도 높은 순','재확인 불가 시 H만 이관, 그 외 현 상태 유지'),
('계정점검','고유 대상 수가 K 이상','M이면 P와 U, H이면 U만, D이면 없음','위험도 높은 순','재확인 불가 시 조치 대상 행이 둘 이상이면 이관, 그 외 현 상태 유지'),
('변경승인','고유 대상 수가 K 초과','M이면 P만, H이면 U만, D이면 없음','기한이 짧은 순','재확인 불가 시 H만 이관, 그 외 현 상태 유지'),
('고객보호','고유 대상 수가 K 이상','M과 H이면 P와 U, D이면 없음','기한이 짧은 순','재확인 불가 시 M만 이관, 나머지는 현 상태 유지'),
('자료보존','고유 대상 수가 K 초과','M과 H이면 P와 U, D이면 없음','위험도 높은 순','재확인 불가 시 미결이 있으면 이관, 없으면 현 상태 유지')]
def derive(k,j,records,K,ex):
 status=''.join(classify(k,r[0]) for r in records)
 def size(ok):
  return len({z for st,r in zip(status,records)if st in ok for z in r[1]}-set(ex))
 lo,hi=size('P'),size('PU');goal=K+j%2
 act='M'if lo>=goal else 'H'if hi>=goal else 'D'
 wanted=('PU' if (act=='M'and j in [1,4,6,7])or(act=='H'and j in [2,3,6,7])else 'P'if act=='M'else'U')if act!='D'else''
 ids=[i for i,x in enumerate(status)if x in wanted]
 mask=''.join('ABC'[i]for i in ids)or '-'
 f='ABC'[min(ids,key=lambda i:records[i][2] if j in (0,2,5,6) else -records[i][3])]if ids else '-'
 escalation=['U'in status,act=='M',len(ids)>=2,act=='H',len(ids)>=2,act=='H',act=='M','U'in status][j]
 return [*status,str(lo),str(hi),act,mask,f,'E'if escalation else'K','Y'if 'U'in status else'N']
def render(rid,title,k,j,rec,K,ex):
 name,cols,rule,_=RULES[k];desk,th,scope,priority,fb=OPS[j]
 record=' '.join(f"{z}({','.join(map(str,r[0]))})/{r[1]}/{r[2]}/{r[3]}" for z,r in zip('ABC',rec))
 context=(P/'src/scope.txt').read_text().splitlines()[[t for names,_ in catalog.values() for t in names.split(',')].index(title)] if title in [t for names,_ in catalog.values() for t in names.split(',')] else '별도 실습 자료다. 재확인 대상'
 prompt=f'{title}. {context} 산정 | {name} 및 {desk}. 세 값은 {cols}. {rule} {record} 제외ID={ex}, K={K}. 적용 조건은 {th}. {scope}. {priority}. {fb}.'
 return dict(id=rid,title=title,k=k,j=j,records=rec,K=K,exclude=ex,question=prompt)
def res(q):return derive(q['k'],q['j'],q['records'],q['K'],q['exclude'])
def create():
 rng=random.Random(291228);combos=list(itertools.product(range(10),range(8)));rng.shuffle(combos)
 base=[];twins=[];keys={};quota=collections.Counter()
 for domain,(titles,nt) in catalog.items():
  for idx,title in enumerate(titles.split(',')):
   k,j=combos.pop();n=len(base)+1;pair=idx<nt;kind='MHD'[n%3];arr=RULES[k][3]
   for attempt in range(10000):
    vals=rng.sample(arr,3);tm=rng.sample(range(2,10),3);danger=rng.sample(range(1,8),3)
    rec=[[list(vals[h]),''.join(sorted(rng.sample('123456789',rng.randint(2,5)))),tm[h],danger[h]]for h in range(3)]
    ex=rng.choice('123456789');K=rng.randint(2,6)
    a=derive(k,j,rec,K,ex)
    if a[5]!=kind or len(set(a[:3]))<2 or not 0<sum(ex in v[1]for v in rec)<3:continue
    if not pair:break
    choices=[]
    for h,(_,_,_,_)in enumerate(rec):
     for col in range(3):
      for candidate in sorted({u[col]for u in arr}):
       y=json.loads(json.dumps(rec));y[h][0][col]=candidate
       if k==6 and y[h][0][0]>=y[h][0][1]:continue
       b=derive(k,j,y,K,ex)
       if a[5]!=b[5] and a[:3]!=b[:3]:choices.append((y,h,col))
    if choices:
     twin,hh,cc=rng.choice(choices);break
   else:raise ValueError(n)
   for container,records in [(base,rec)]+([(twins,twin)]if pair else []):
    id=f'T{len(container)+1+(80 if container is twins else 0):03}'
    x=render(id,title,k,j,records,K,ex);x.update(area=domain,family=f'CY{n:02}',arm='B'if container is twins else 'A' if pair else 'single')
    keys[id]=res(x);container.append(x);quota[domain]+=1
 assert len(base)==80 and len(twins)==20 and quota==dict(COM=15,WAF=25,EDR=30,XDM=20,OPS=10)
 return base+twins,keys
FORM="""합성 관제 시험. 아래 각 문항은 독립된 지역 규정에 따른다. 모두 숫자 비교이며 시간은 동일 기준이다. 각 A,B,C는 '행(세 값)/영향ID묶음/남은분/위험도'다. 보고나 신고는 대조할 주장일 뿐이고 각 정책과 세 행만 판정 근거다. 235는 서로 다른 ID 2,3,5를 뜻한다. ID는 한 자리씩, 행 사이 중복은 한 번만 센다. 제외ID는 고유 수 계산에서만 빼고 행 판정과 조치에서는 빼지 않는다. 행별로 가능한 모든 값에서 조건이 참이면 P, 모두 거짓이면 N, 둘 다 가능하면 U다. 미상은 행마다 독립이다. P인 행의 영향ID 합집합 크기가 하한이고 P 또는 U인 행의 합집합 크기가 상한이다. 집계 조건을 반드시 만족하면 M(즉시 조치), 만족할 수도 있으나 불확실하면 H(검토 보류), 불가능하면 D(종료)다. 조치 대상 행과 그중 최우선 한 행을 규정대로 고른다. 확인 실패 시 이관은 E, 현 상태 유지는 K이다. 미결 행은 U를 말한다. 행 중 U 존재 여부를 Y/N으로 적는다.
각 문항마다 아래 공백 구분 한 줄만 반환한다. 다른 해설, 마크다운, 코드 작성은 금지한다. 형식은 '문항ID ABC각판정세글자 하한 상한 집계판정 조치행알파벳순 최우선행 실패대안 미결여부'다. 대상이나 최우선이 없으면 각각 - 기호를 쓴다. 수치와 범위는 각 사례마다 따로 결정한다."""
if __name__=='__main__':
 q,key=create()
 (P/'07/format.txt').write_text(FORM)
 lines('07/questions.jsonl',q);dump('07/key.json',key)
 dump('07/policies.json',dict(observation=[r[:3] for r in RULES],operation=OPS))
 twins=[]
 for x in q[80:]:
  y=next(t for t in q[:80]if t['family']==x['family'])
  assert x['question']!=y['question']
  diff=[(t,u,v) for t,(u,v)in enumerate(zip(itertools.chain(*(r[0] for r in y['records'])),itertools.chain(*(r[0] for r in x['records']))))if u!=v]
  assert len(diff)==1 and key[x['id']][5]!=key[y['id']][5]
  i,old,new=diff[0]
  twins.append(dict(family=y['family'],before=y['id'],after=x['id'],row='ABC'[i//3],field=RULES[y['k']][1].split(',')[i%3],old=old,new=new,change=key[y['id']][5]+'→'+key[x['id']][5]))
 write('08/pairs.csv',twins)
 write('09/bounds.csv',[dict(id=x['id'],area=x['area'],ABC=''.join(key[x['id']][:3]),low=key[x['id']][3],high=key[x['id']][4],decision=key[x['id']][5],uncertain=key[x['id']][-1])for x in q])
 print(collections.Counter(y[5]for y in key.values()),collections.Counter(y[-1]for y in key.values()),len(twins))
