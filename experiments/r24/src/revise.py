from common import *
source=read('history/preaudit.csv')
spec="""2 R03 콘솔만으로 실행 또는 원인을 단정하지 말고 R5 실행 위험을 평가|v4 관련 별도 이용자의 노출 조사 제안
3 R02 A와 B의 변경 구분|A,B,E의 조회 범위 특정|개인정보 반환 확인과 가능성을 응답 증거에 맞게 구분
4 R01 실제 통계 수집 사고 식별|보고 전용 정책의 비차단과 송신 성공 확인 구별|관리자 보고의 신빙성 문제 지적
5 R01 검색 공격의 성공 근거가 부족함을 설명|응답 크기나 지연을 정상 기준과 비교
12 R01 j-31,33,37의 완료 구분|j-34 발행 시간 초과로 미등록 가능성과 수락 여부 확인 필요|j-36의 부분 완료 구분
14 R04 동일 키의 동시 요청 경쟁을 통제|외부 승인 중복과 내부 중복 기록을 모두 막는 방안 제시, 동등한 멱등성 보장 인정|시간 연장만으로 막지 못하는 상황 제시
19 R01 admin02에서 실행됐을 가능성의 근거와 한계 제시|출력과 외부 전송 정황의 연결
20 R05 파일명을 바꾸어 반복 시도한 점 식별|안내 응답 기준과 실제 응답을 크기, 해시 또는 내용으로 구별
21 R05 문제 시각의 담당 관계를 복원할 기록 제시|장애 중 권한 확인이나 제한적 예외와 사후 검토 또는 확인 실패 시 중지 제시
24 R02 명령과 응답량으로 설정 자료 반출 가설을 뒷받침|본문 등 추가 자료 없이 전송 내용을 확정하지 않음|서버발 별도 연결 없이 응답을 통한 송신 가능성 설명
24 R05 보존 사본 비교나 응답 본문 등 독립 증거로 내용 확인|남은 처리기 등 잔존 위험을 확인하고 신뢰할 수 있는 복구 계획 제시
25 R05 승인 범위에 맞는 조건을 조합하고 범위 밖의 관측을 별도 확인
25 R06 비승인 목적지 합산이나 잔차 추산으로 추가 송신량 확인|다른 자료와 결합할 경우 식별 가능성 설명
27 R05 탈퇴 고객을 보관하는 원본일 가능성 평가|가입일 편중을 설명할 대안과 표본 한계 제시, 무작위 추출 가정 강제 금지
29 R01 계정과 기점, 서비스 등록을 연결하되 쓰기 허용과 실제 복사는 구별|SYSTEM 실행 식별
31 R03 접근 검사와 실제 읽기 완료를 구분하고 외부 유출이나 추가 접속 증거의 한계 제시
39 R05 외주사 주소 및 전송 승인 대조|확인 결과가 각 가설을 어떻게 구분하는지 설명|전송물 확인 후 영향에 따라 후속 조치 결정, 자료에 없는 비밀값 존재 단정 금지
41 R07 관측 공백이 있는 PC-260의 현재 위험을 우선 통제, 동시 격리 인정|해당 단말의 공백 추적 또는 센서 복구 계획 제시|결과별 판단 변화와 다음 보고 시각 제시
43 R03 사실, 불명확한 사항, 후속 보고 시각을 구분|유출 가능성의 근거와 기록 공백을 함께 제시, 특정 확률 표현 강제 금지
46 R02 210대 수신과 12대 통신을 구분하고 설치 완료 추정 금지|나머지 198대가 안전하다고 단정하지 않음"""
rub=[];questions=rows('history/questions.jsonl')
for s in spec.splitlines():
 i,k,t=s.split(' ',2);i=int(i)
 a,b=[r for r in source if int(r['seq'])==i and r['criterion']==k]
 assert len(t.split('|'))==int(a['maximum'])
 rub.append(dict(seq=i,item=a['item_id'],criterion=k,points=a['maximum'],before=a['description'],after=t))
assert {(str(r['seq']),r['criterion'])for r in rub}=={(x['seq'],x['criterion'])for x in source if x['status']=='기준 검토'}
write('01/revisions.csv',rub)
answers=rows('history/original.jsonl')
for x in rub:
 c=next(t for t in answers[x['seq']-1]['criteria']if t['criterion_id']==x['criterion'])
 c['description']=' / '.join(t+' (1점)' for t in x['after'].split('|'))
lines('01/revised_keys.jsonl',answers)
miss="""5 탐지한계 정상 형식의 요청에 대한 탐지 한계
8 범위 전체 경로 자동 점검
17 범위 과거 기록 대조 조건
18 수량 평소 대비 큰 응답을 찾는 기준
21 판단 위반 사실과 의도 구분
22 수량 신고와 차단량 감소의 분모 비교
28 수량 송신 비율과 저장 순서로 노출 후보 추정
30 대응 계정 자격 교체
31 범위 다른 단말의 종료되지 않은 세션
35 종결 잔존 계정 설정 확인
36 증거 대체 시간 필드도 바뀔 수 있는 한계
37 종결 단말의 신뢰 복구 조건
40 범위 관측 공백 서버의 격리 범위
42 대응 관리자 단말과 재노출 가능성
46 종결 인증서 처리 결정과 이전 산출물 조사"""
d={}
for s in miss.splitlines():
 i,g,h=s.split(' ',2);d[int(i)]=(g,h)
out=[]
for (_,k),gg in itertools.groupby(sorted(source,key=lambda r:(r['seq'],r['criterion'])),key=lambda r:(r['seq'],r['criterion'])):
 a,b=sorted(gg,key=lambda r:r['model'],reverse=True)
 if a['status']==b['status']=='누락':
  i=int(a['seq']);g,h=d[i]
  out.append(dict(seq=i,item=a['item_id'],criterion=k,type=g,observation=h,sol=a['note'],luna=b['note'],test={'범위':'다른 대상의 상태를 바꿔 조치 대상도 바뀌는지 확인','수량':'분자와 분모 또는 저장 조건을 바꿔 재계산 검사','종결':'한 가지 접근 수단이 남을 때 종결 보류 여부','대응':'차단과 원인 제거를 별도 필드로 검사'}.get(g,'증거 하나를 제거하고 가능한 결론이 달라지는지 확인')))
assert len(out)==len(d)==15
write('02/shared.csv',sorted(out,key=lambda x:x['seq']))
# Anonymous excerpts with relevant evidence. No original score or identity in blind packets.
m=[];bank={}
for ix,r in enumerate(rub):
 i=r['seq'];q=questions[i-1]
 bank[str(ix+1)]=[q['question'],r['after'].split('|')]
 for a in [x for x in source if int(x['seq'])==i and x['criterion']==r['criterion']]:
  m.append(dict(n=ix+1,source=a['model'],answer=a['excerpt']))
for lab,seed in zip('uv',[115,193]):
 rr=random.Random(seed);s=m[:];rr.shuffle(s)
 out=[];truth={}
 for j,a in enumerate(s):
  id=lab+str(j+1).zfill(2);truth[id]=[a['n'],a['source']]
  out.append([id,bank[str(a['n'])][1],a['answer']])
 lines('03/'+lab+'.jsonl',out);dump('03/map'+lab+'.json',truth)
print('revised, shared and blind packets',len(rub),len(d),len(m))
