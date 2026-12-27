from common import *
from cases import RULES,OPS
from grade import Q
concepts=[
 '시계 보정은 오차 상한과 하한을 모두 적용한다. 하나의 시각으로 고정하지 않는다.',
 '종료 시각은 적용 구간 바깥에 있다. 시작이 비어도 종료 경계를 넘은 기록은 판정할 수 있다.',
 '보고 건수는 재전송을 포함할 수 있다. 확인된 최소와 가능한 최대를 구분한다.',
 '전송과 수신은 키가 연결돼야 한다. 상태 공백으로 키 충돌이 사라지지 않는다.',
 '대기 상태는 확정 건수가 아니다. 철회 여부를 확인해야 증빙의 효력이 정해진다.',
 '정정은 시계가 아니라 차수로 판단한다. 동률이면 별도의 충돌 규칙이 필요하다.',
 '가능한 분자는 확정 건수부터 한 건 증가한 값까지다. 총량은 고정된다.',
 '허용 구간의 시작과 끝에서 같은 초를 다르게 취급한다.',
 '같은 이름도 세대가 다르면 다른 대상이다. 결과와 귀속 조건을 함께 본다.',
 '완료에는 모든 필수 근거가 있어야 한다. 반증이 하나면 다른 공백이 있어도 제외한다.']
tests=[
 '최소 시각 > 마감이면 P, 최대 시각 ≤ 마감이면 N, 다음은 U.',
 '접수 ≥ 종료면 N. 나머지 중 시작 미상은 U, 접수 ≥ 시작은 P, 나머지는 N.',
 '건수−최대중복 ≥ 기준이면 P, 건수 < 기준이면 N, 나머지는 U.',
 '키 불일치 또는 취소는 N. 키 일치면 수신 성공 P, 미상 U.',
 '철회 또는 확인+대기 < 2이면 N. 확인 ≥ 2이고 미철회면 P. 나머지는 U.',
 '큰 차수의 판정만 적용. 동률에서 원본 1은 U, 원본 0은 N.',
 '확정×100 ≥ 기준×총수면 P. (확정+1)×100 < 기준×총수면 N. 나머지는 U.',
 '최소>0이고 최대≤한도이면 P. 최대≤0 또는 최소>한도면 N. 나머지는 U.',
 '저장 실패나 알려진 세대 불일치면 N, 일치하면서 저장 성공이면 P. 나머지는 U.',
 '서버 또는 원장 0이나 취소 1이면 N. (1,1,0)은 P. 나머지는 U.']
def make():
 bases=read('16/knowledge_snapshot.csv')
 bridge=['KM-CLAIM','KM-DECISION','KM-FIT','KM-DESIGN']
 cards=[]
 for typ,allrules in [('E',RULES),('O',OPS)]:
  for j,rr in enumerate(allrules):
   label=rr[0];key=typ+str(j)
   if typ=='E':
    texts=[f'입력 필드 순서는 {rr[1]}. {rr[2]}',concepts[j],tests[j],f'{rr[1]} 값을 각 행에 따로 대조해 P,N,U를 기록한다. U는 확정 집계에서 제외하고 상한에서만 포함한다. 제외ID로 행 상태를 바꾸지 않는다.']
   else:
    th,scope,order,fail=rr[1:]
    texts=[f'적용 조건은 {th}. {scope}. {order}. {fail}.',
     '서로 다른 대상 수를 먼저 구한다. 하한으로도 충족하면 즉시 조치하고 상한에서만 충족하면 보류한다. 조치 범위는 영향 ID의 개수와 다를 수 있다.',
     '경계값은 '+('K 자체'if j%2==0 else 'K+1')+'이다. 하한이 경계 이상이면 M, 상한이 경계보다 작으면 D, 나머지는 H다. '+scope+'.',
     f'해당하는 조치 대상 행만 골라 {order}으로 한 건을 고른다. 대상이 없으면 우선순위도 비운다. 실패 대안은 독립 판정한다. {fail}. 이관 E, 현 상태 유지 K다.']
   for n,t in enumerate(texts,1):
    code=key+'-L'+str(n)
    card=dict(id=code,unit=key,level=n,title=label,authority='현행 모의 내부 규정',source=key+'-L1' if n>1 else 'SIM-'+key,parent=key+'-L'+str(n-1)if n>1 else None,design=bridge[n-1],text=t)
    cards.append(card)
    path=P/f'16/security-review/L{n}/{key}.md'
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(f"---\nid: {code}\nlevel: L{n}\ntitle: {label}\ndomain: security-review\nstatus: draft\norigin: synthetic\nreferences: [{card['source']}, {card['design']}]\n---\n\n# {label}\n\n{t}\n")
 lines('16/cards.jsonl',cards)
 mapping=[]
 for i,x in Q.items():
  for unit in ['E'+str(x['k']),'O'+str(x['j'])]:
   for n in range(1,5):
    mapping.append(dict(item=i,family=x['family'],unit=unit,level=n,card=unit+'-L'+str(n),evidence='SIM-'+unit,criteria='ABC,미결'if unit[0]=='E'else'하한,상한,판정,범위,우선순위,대안'))
 assert set(bridge)<={x['id']for x in bases}
 write('16/links.csv',mapping)
 print('cards',len(cards),len(mapping))
if __name__=='__main__':make()
