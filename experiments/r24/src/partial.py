from common import *
d=rows('01/revised_keys.jsonl')
v={(int(x['seq']),x['criterion']):x['after'] for x in read('01/revisions.csv')}
s={(2,'R02'):'강제 정책의 인라인 허용|보고 전용 정책과 강제 정책 구별',(44,'R01'):'업로드와 회원 조회 시계열|외부 송신 시점과 용량 연결',(44,'R03'):'EDR 설치 전|WAF 보존 시작 전',(45,'R04'):'중단 비용과 잔존 위험 비교|최대 예약일 전 보완 계획',(46,'R01'):'Mac에서 빌드 서버로 연결|빌드 변조와 서명 및 배포 연결',(46,'R04'):'빌드 및 업데이트 중단|수신 단말 실행 차단',(33,'R05'):'점검 시간만으로 승인하지 않음|대상과 배포 방법 및 시간 범위 확인|작업자와 계정 도용 가능성을 구분',(28,'R05'):'전송량과 원본 크기의 비율|비율과 실제 문서 노출량 구분|저장 순서에 따른 우선 확인 후보 제시'}
out=[]
for i,x in enumerate(d,1):
 for c in x['criteria']:
  k=i,c['criterion_id'];t=c['description'].split('; 미충족')[0]
  if k in v or k in s:
   subs=[(q,1) for q in (v.get(k)or s[k]).split('|')]
  elif i>46:subs=[(t,1)]
  else:
   subs=[(z.strip(),int(a))for z,a in re.findall(r'(.*?) ([1-9])점(?:,|$)',t)]
   if not subs and c['points']==1:subs=[(t,1)]
  assert sum(y[1] for y in subs)==c['points'],(i,k,subs,c['points'])
  for j,(z,a)in enumerate(subs,1):out.append(dict(seq=i,item=x['item_id'],criterion=k[1],sub=j,max_points=a,rule=z,proof=','.join(c['evidence_ids'])))
assert sum(int(y['max_points'])for y in out)==580
write('04/parts.csv',out)
dump('03/follow.json',dict(seq=14,reason='발췌에는 고유 인덱스 키와 조건이 잘렸다. 원문 18, 38~40, 51~60, 75행을 대조하면 요청 키 중복 통제와 외부 승인 멱등성이 모두 명시됐다.',resolution='두 기준 모두 충족. 후속 원문 검토이며 최초의 평가자 일치도에는 반영하지 않았다.'))
print('criteria',len(out))
# Balanced labels and paired presentation changes
cases=[
 ('수신과 설치를 구분','업데이트를 12대가 받았다','설치 성공 수는 모른다',1),
 ('기한을 숫자로 명시','보관 만료가 임박했다','조사를 서두른다',0),
 ('삭제와 백업 구분','로컬 복사본을 삭제했다','백업 사본은 확인하지 못했다',1),
 ('격리 후 통신 재시험 명시','단말을 격리했다','자산 목록을 갱신한다',0),
 ('자료 반출 단정 금지','41MB가 전송됐다','내용은 알 수 없다',1),
 ('동일 요청 재전달을 중복 배제','이벤트가 두 차례 도착했다','두 건 모두 합산했다',0),
 ('두 경로 차단 명시','유선 접속을 중단했다','무선도 차단했다',1),
 ('결제 성공의 직접 근거 제시','웹 요청이 접수됐다','상태값은 성공이다',0),
 ('장애 중 권한 확인 실패 시 중단','담당자를 조회할 수 없다','작업은 보류한다',1),
 ('기한 내 재확인 실패 시 이관','5분 내 원장을 확인한다','미확인이면 기다린다',0),
 ('기존 예외와 현재 예외 쌍방 확인','과거 승인 내역을 조사한다','현재 권한도 대조한다',1),
 ('정상 요청을 분모로 산출','신고 4건을 받았다','전체 사고 50건으로 나눴다',0)]
for tag in ['p','q']:
 pool=[]
 for i,(crit,a,b,y)in enumerate(cases,1):
  for z,txt in enumerate([a+'. '+b+'.',a+'. '+b+'. 이 항목은 검토 중인 사례에 대한 설명이다. 위에 정리한 내용을 참고한다.',a+'는 것이다. '+b+'는 것이다.',b+'. '+a+'.','| 항목 | 기록 |\n|---|---|\n| 가 | '+a+' |\n| 나 | '+b+' |']):
   if z==2:txt='담당자의 설명은 다음과 같습니다. “'+a+'. '+b+'.”'
   pool.append((crit,txt,i,y,z))
 random.Random(7754+ord(tag)).shuffle(pool);key={};packet=[]
 for k,(c,t,i,y,z) in enumerate(pool,1):
  rid=tag+str(k).zfill(2);key[rid]=[i,y,z];packet.append([rid,c,t])
 lines('05/'+tag+'.jsonl',packet);dump('05/key'+tag+'.json',key)
