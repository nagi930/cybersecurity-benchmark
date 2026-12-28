"""Standalone observations and follow-up checks for first-line analysts."""
from .incident_review import *
import re
from .build_review import add,prefix

def singles():
 # (competency, intake question, official evidence, event and interpretation for each arm, limitation, verification)
 login={2:('INTER','로컬 대화형 로그온'),3:('NET','네트워크 로그온'),5:('SERVICE','서비스 시작에 따른 로그온'),7:('UNLOCK','잠금 해제'),10:('RDP','원격 데스크톱 로그온'),11:('CACHED','캐시된 자격 정보로 로그온')}
 for i,(a,b,job,check) in enumerate([
 (10,3,'야간 지원','원격 세션 관리자 기록과 파일 공유 감사 기록'),
 (5,2,'배포 전용 계정 사용','서비스 제어 관리자의 실행 기록과 콘솔 사용자'),
 (7,10,'휴면 단말 재사용','잠금 직전 세션과 원격 연결 원장'),
 (11,2,'출장용 노트북 접속','도메인 컨트롤러 연결 상태와 인증 패키지'),
 (3,5,'백업 계정 호출','공유 접근 감사와 서비스 시작 로그'),
 (2,7,'공용 키오스크 조작','직전 잠금 기록과 세션 개설 시각')]):
  host='WIN-'+str(30+i)
  def event(t):
   return (js(Computer=host,Channel='Security',EventID=4624,TargetUserName='duty'+str(21+i),TargetLogonId=hex(835+i),LogonType=t),f'LogonType={t}',login[t][1])
  yield ('E14-K001',job+' 관련 기록입니다. '+host+'에서 성립한 로그온 유형', ['W4624-WHERE']+['W4624-'+login[t][0]for t in (a,b)],event(a),event(b),'성공한 로그온만으로 사용자 본인 여부나 이후 업무 수행은 알 수 없습니다.',check)
 # Each view is a subset of the original event; details are not inferred from the image alone.
 sy={1:('P1','새 프로세스 생성'),3:('NET','프로세스와 연결된 네트워크 활동'),5:('TERM','프로세스 종료'),7:('IMGLOAD','프로세스의 모듈 적재'),8:('RTHREAD','다른 프로세스에 스레드 생성'),10:('ACCESS','다른 프로세스 열기'),11:('CREATE','파일 생성 또는 덮어쓰기'),13:('REG13','레지스트리 값 변경'),22:('DNS','DNS 조회')}
 for i,(a,b,skill,job,more,check) in enumerate([
 (1,5,'E32-K001','정산 앱이 재시작됐다는 신고','재시작을 확정하려면 같은 호스트에서 앞뒤 실행 인스턴스도 찾아야 합니다.','생성과 종료의 ProcessGuid 및 시각'),
 (22,3,'C04-K004','외부 도메인 접점 조사','조회나 연결 자체로 파일 전송까지 입증되지 않습니다.','질의 결과 주소와 연결 GUID 및 송신량'),
 (11,1,'E08-K005','뷰어 설치 중 산출물 점검','해당 프로그램의 어떤 기능이 수행됐는지는 별개입니다.','생성 대상 경로와 실제 실행 이미지 해시'),
 (7,11,'E16-K002','인쇄 모듈 업데이트','모듈의 특정 함수가 호출됐는지는 알 수 없습니다.','적재 이미지 경로와 배포본 서명'),
 (13,11,'E32-K003','환경 설정 변경','설정이 프로그램에 반영됐다는 증거는 없습니다.','수정 대상과 재기동 후 실제 설정'),
 (10,8,'E32-K004','지원 도구의 타 프로세스 관여','이 행위만으로 메모리에서 정보가 유출됐다고 단정할 수 없습니다.','원본과 대상 GUID 및 승인된 진단 작업'),
 (5,3,'E36-K002','에이전트 대응 효과 확인','파일이 디스크에서 격리됐는지는 알 수 없습니다.','파일 해시별 격리 결과와 경로 재조회'),
 (1,13,'E09-K003','자동 시작 등록 점검','다음 부팅에서 자동으로 다시 실행될지는 알 수 없습니다.','변경된 값과 다음 부팅의 실행 계보')]):
  def event(t):
   return (js(Channel='Microsoft-Windows-Sysmon/Operational',Computer=f'LAB-{i+11}',UtcTime='2026-11-17 '+clock(110+i),EventRecordID=4000+i,EventID=t),f'EventID={t}',sy[t][1])
  yield skill,job+' 과정에서 수집한 Sysmon 헤더입니다. 이 한 건이 기록한 행위', ['SYSMON-'+sy[t][0]for t in (a,b)],event(a),event(b),more,check
 for i,(a,b,section) in enumerate([(200,202,'증명서 발급'),(502,500,'문서 변환'),(202,500,'휴면 계정 복원'),(200,502,'카드 신청')]):
  code={200:('RFC9110-200','HTTP 요청 성공'),202:('HTTP-202','처리 완료 전 요청 접수'),500:('HTTP-500','서버의 예기치 못한 오류'),502:('HTTP-502','게이트웨이가 유효한 상위 서버 응답을 받지 못한 상태')}
  def ev(t):
   return (f'192.0.2.{12+i} - - [18/Nov/2026:09:01:12 +0000] "POST /jobs/{i+121} HTTP/1.1" {t} 98 "-" "Portal/2"',f'HTTP 상태 {t}',code[t][1])
  yield 'W02-K001',section+' 요청이 접수된 창구의 접근 기록입니다. HTTP 수준에서 확인한 결과',[code[t][0] for t in (a,b)],ev(a),ev(b),'상태 코드 하나로 영구 저장된 업무 결과까지 판별할 수 없습니다.','작업 ID별 처리 원장과 최종 응답 내용'
 for i,(a,b,section) in enumerate([('ALLOW','BLOCK','상담 녹취'),('BLOCK','ALLOW','공급처 조회')]):
  def ev(act):
   return (js(timestamp=1794956460000,action=act,terminatingRuleId='OfficeOnly'if act=='BLOCK' else 'Default_Action',nonTerminatingMatchingRules=[dict(ruleId='BotCheck',action='COUNT')],httpRequest=dict(uri='/help/'+str(40+i),clientIp='192.0.2.26',requestId='gw'+str(106+i))),f'action={act}','WAF 통과' if act=='ALLOW' else 'WAF 차단')
  yield 'W38-K001',section+' 요청이 BotCheck 집계에 포함됐습니다. AWS WAF가 내린 최종 조치',['AWS-ACTION','AWS-COUNT','AWS-DEFAULT'],ev(a),ev(b),'COUNT 일치만으로 최종 처리를 알 수 없고 후속 요청이나 다른 경로까지 판단할 수도 없습니다.','같은 요청 ID의 프록시 응답과 원본 서버 도달 기록'
 for i,acct in enumerate(['temp-pay','old-sync']):
  def fail(sub):
   return (js(Computer='FS-'+str(i+5),Channel='Security',EventID=4625,TargetUserName=acct,Status='0xC000006D',SubStatus=sub,LogonType=[3,10][i]),'SubStatus='+sub,'계정 이름 오류'if sub.endswith('4')else'암호 불일치')
  yield 'E14-K003',acct+' 작업 중 실패한 로그온입니다. 감사 이벤트의 세부 실패 사유',['W4625-BADPWD','W4625-NOUSER'],fail('0xC0000064'),fail('0xC000006A'),'시도자의 고의나 침해 여부는 한 번의 실패로 확정되지 않습니다.','같은 출발지의 전후 성공 이력과 작업 계정 설정'
 for i,domain in enumerate(['vpn','store']):
  def dns(code):
   return (f';; ->>HEADER<<- opcode: QUERY, status: {code}, id: {810+i} ; QUESTION: {domain}.example.invalid. IN AAAA ; ANSWER: 0 ; AUTHORITY: SOA ; flags: qr aa','status='+code,'해당 이름 없음'if code=='NXDOMAIN'else'이름은 있지만 요청한 AAAA 레코드 없음')
  yield 'C04-K005','사내 시험 존의 권한 서버가 보낸 최종 응답입니다. IPv6 조회 결과가 비어 있는 이유',['DNS-NXDOMAIN','DNS-NODATA'],dns('NXDOMAIN'),dns('NOERROR'),'다른 시점이나 다른 이름을 이용한 접속 여부까지 알 수 없습니다.','같은 시각의 A 레코드 응답과 클라이언트 연결 기록'

def basic(out):
 for j,(skill,intro,sources,left,right,limit,check) in enumerate(singles()):
  if j in {1,2,3,4,5,7,8,12,15,16,19,21}:continue
  for arm,((log,field,actual),(_,alt,wrong)) in enumerate([(left,right),(right,left)]):
   q=intro+'을 판독하십시오. ‘'+left[2]+'’, ‘'+right[2]+'’ 중 어느 쪽인지, 각 경우의 필드 값을 들어 설명하십시오. 이 기록의 한계와 추가 확인 자료도 적으십시오.'
   q=re.sub(r'([가-힣])을 판독',lambda m:m[1]+('을'if (ord(m[1])-44032)%28 else '를')+' 판독',q)
   rule=f'{field}에 해당하는 의미는 {actual}입니다. {wrong}에 대응하는 값은 {alt}입니다.'
   ans=f'이 기록에서 확인한 결과는 {actual}입니다.'
   tests=[(3,actual+' 식별 3점',ans,[1],field+'의 의미를 해당 기록 유형에서 해석합니다.',sources),
     (4,field+' 확인 2점, 비교 대상 '+alt+'의 의미 2점',rule,[1],f'비교한 두 상태는 {field} 및 {alt}에서 구별됩니다.',sources),
     (1,limit[:-1]+' 1점',limit,[1],actual+'에서 확인할 수 있는 범위가 한정됩니다.',sources),
     (2,check+' 확인 2점',check+'을 확인합니다.'if (ord(check[-1])-44032)%28 else check+'를 확인합니다.',[1],check+' 자료와 비교해야 사건의 범위를 정할 수 있습니다.',sources)]
   add(out,prefix(skill),skill[:3],101+2*j+arm,f'OBS-{j+1:02}',skill,'EL1','concept',q,[log],tests,'이 행의 의미는 '+wrong+'입니다.',field+'에 해당하는 사실과 '+alt+'에서 확인할 사실은 구분해야 합니다. '+limit,None,sources)
 assert j==23

def applied(j,arm):
 """Each shift question tests one predicate against a concrete source record."""
 i=j%6;g=j//6
 small=['법인카드','입사 서류','교육비','근태','수리 내역','상담 기록'][i]
 uid='user'+str(96+i);req='req-'+str(770+i);asset='PC-'+str(31+i)
 if g==0:
  rights=['read','edit','export','share','print','archive']
  op=rights[i];person,domain,scope,mode,start,end=uid,'hr',small,op,'07:00','12:00'
  args=[person,domain,scope,mode,start,end]
  if not arm:args[i]=['temp1','hq','재고',rights[(i+1)%6],'11:00','10:00'][i]
  p,b,s,m,a,z=args
  return ('C06-K001','GL-AUTHZ CS-AUTHZREQ',f'{small} 시스템에서 인증을 통과한 요청입니다. 정책에 비춰 이 작업에 대한 권한이 있었는지 판정하십시오.',
   ['현행 허가 규칙은 한 건이며 모든 칸이 맞아야 합니다. 시간 구간은 시작 포함, 종료 제외입니다.',f'grant uid={p} team={b} resource="{s}" operation={m} valid=[{a},{z})',f'10:00:00Z authn=ok uid={uid} team=hr resource="{small}" operation={op} req={req}'],
   '허가 범위에 듭니다.','허가 범위를 벗어납니다.',f'허가 원장의 {["주체","조직","자료","동작","개시 시각","만료 시각"][i]} 값은 {args[i]}입니다.',f'요청의 비교 값은 {[uid,domain,scope,mode,"10:00","10:00"][i]}입니다. 인증 결과와 별도로 허가 조건 전체를 적용합니다.',
   '실제로 수행되었는지는 요청 ID에 대응하는 서비스 감사 결과로 검증합니다.')
 if g==1:
  t=clock(75+i*65);xid='b-'+str(210+i);url='/portal/'+str(200+i)
  tags=['header','query','body','geo','anomaly','automation']
  term=['regional','upload','office','guest','api','limit'][i]
  log=js(timestamp=1794956460000+i*1000,httpRequest=dict(uri=url,requestId=req),action='BLOCK'if arm else'ALLOW',terminatingRuleId=term if arm else 'Default_Action',nonTerminatingMatchingRules=[dict(ruleId=tags[i],action='COUNT')])
  extra=js(timestamp=1794956460000+i*1000,httpRequest=dict(uri=url,requestId=xid),action='BLOCK',terminatingRuleId=term)
  return ('W38-K001','AWS-ACTION AWS-COUNT AWS-DEFAULT',f'{small} 화면의 {req}에 대해 {term} 규칙으로 차단됐다는 설명을 검토하십시오. 두 요청을 구별하십시오.',
   [log,extra]if i%2 else[extra,log],'해당 규칙으로 차단됐습니다.','해당 요청은 기본 동작으로 통과했습니다.',
   f'{req}의 종료 규칙은 '+(term if arm else'Default_Action')+'이고 최종 조치는 '+('BLOCK'if arm else'ALLOW')+'입니다.',
   f'{tags[i]}의 COUNT는 검사 종료 근거가 아닙니다. 같은 URI의 {xid}는 별건입니다.',
   '실제 업무 중단 범위는 같은 요청 ID의 게이트웨이 응답과 별도 재시도 내역으로 확인합니다.')
 if g==2:
  clk=clock(131+i*45);ip='203.0.113.'+str(40+i);a,b=newset(random.Random(i*19),'p',2)
  pid=3200+i*4
  attrs=[asset,a,ip,443,True,'tcp'];val=attrs.copy()
  if not arm:val[i]=['ALT-20',b,'192.0.2.81',9443,False,'udp'][i]
  fields=['Computer','ProcessGuid','DestinationIp','DestinationPort','Initiated','Protocol']
  link=js(EventID=3,UtcTime=clk,ProcessId=pid,**dict(zip(fields,val)))
  return ('E29-K001','SYSMON-NET SYSMON-GUID',f'{asset}에서 조사 중인 실행 인스턴스가 {ip}의 TCP 443으로 먼저 연결한 기록인지 판정하십시오.',
   [f'조사 범위는 {asset}의 {a}입니다. GUID는 단말 안에서만 구별되는 별칭이고 Initiated=true는 로컬 시작입니다.',js(EventID=1,Computer=asset,Image=f'agent{i}.exe',ProcessGuid=a,ProcessId=pid,UtcTime=clock(110+i*45)),link],
   '지정한 실행의 발신 연결에 해당합니다.','제시된 이벤트는 지정한 발신 연결 조건에서 벗어납니다.',
   f'연결 행의 {fields[i]} 값은 {val[i]}입니다.',f'이 필드에서 필요한 값은 {attrs[i]}입니다. 단말과 ProcessGuid를 기준으로 실행을 연결한 뒤 목적지, 방향, 프로토콜을 함께 검사합니다.',
   '누락된 별도 연결이나 실제 전송 내용은 같은 시간대의 네트워크 원장으로 확인합니다.')
 if g==3:
  when=clock(60+i*22);cut=clock(62+i*22);label=['사외 접근 금지','동의 철회','기기 분실에 따른 접근 제한','긴급 접근 종료','퇴사 처리','협력사 계약 종료'][i]
  skew=[1,3,-2,5,7,-4][i]
  event=clock(62+i*22+skew+(i%2 if arm else -1-i%2))
  return ('C17-K003','LOG-CLOCK TIME-Z',f'{label} 효력 발생 이후에 {small} 조회 요청이 시작됐는지 판정하십시오. 보정한 시각을 제시하십시오.',
   [f'정책 효력은 {cut}Z부터입니다. 요청 시작을 기준으로 합니다.',f'{when}Z ntp host=app{i} local_minus_utc={skew:+}s uncertainty=0s',f'{event} app{i} started GET /items/{i} id={req} user={uid}',f'{clock(110+i*22)}Z collector persisted id={req}'],
   '효력이 발생한 뒤의 요청에 해당합니다.','효력 발생 전의 요청입니다.',
   f'기록 시각 {event}에서 시계 오차 {skew:+}초를 빼면 {clock(62+i*22+(i%2 if arm else -1-i%2))}Z입니다.',
   f'기준 시각 {cut}Z와 같을 때부터 적용합니다. 수집기 저장 시각으로 대체할 수 없습니다.',
   '실제 본문 열람은 응답 게이트웨이의 해당 요청 완료 기록으로 구별합니다.')
 if g==4:
  p=f'/reports/{i+6}';f='cc-'+str(32+i);loc='cache-'+str(i);owner='t'+str(61+i);other='t'+str(32+i)
  vals=[owner,'private',f,'HIT',1700,'2026-11-18']
  if not arm:vals[i]=[other,'public',f+'-v2','MISS',0,'2026-11-17'][i]
  own,kind,key,state,size,date=vals
  return ('W22-K003','CACHE-KEY RFC9111-PRIVATE',f'{small} 조회 과정에서 {owner} 소유의 18일 전용 문서가 다른 조직에 공유 캐시를 통해 반환됐는지 검토하십시오.',
   ['응답 행은 이 요청의 유일한 인도 기록입니다. HIT만 저장본 재사용이며 private은 소유 조직 전용, public은 공용입니다.',f'09:20 {req} authenticated tenant={other}',f'{loc} entry={f} owner={own} visibility={kind} edition={date}',f'{loc} entry={f}-v2 owner={other} visibility=private edition=2026-11-18',f'09:21 {req} GET {p} cache={loc} entry={key} {state} status={200 if size else 304} body_bytes={size}'],
   '조사 중인 전용 문서의 교차 전달이 확인됩니다.','이 요청에서는 지정한 캐시 문서의 교차 전달을 배제할 수 있습니다.',
   '이 사건을 가르는 '+['소유 조직','공개 범위','캐시 키','재사용 상태','본문 크기','문서 기준일'][i]+f' 값은 {vals[i]}입니다.',
   f'{other}의 응답이 {owner}의 18일 전용 사본과 연결되고 HIT에 본문이 실려야 합니다. URL만 같아서는 부족합니다.',
   '다른 조직에 대한 추가 노출은 POP별 전송 이력과 당시 사본으로 확인합니다.')
 state,check,rule=[
  ('applied','단말 적용 이력','격리 요청 접수'),('completed','대응 완료 원장','대기열 등록'),('active','현재 장비 조회','이전 버전의 성공'),('blocked','별도 연결 시험','허용된 관리 통신'),('denied','재연결 감사','이전 세션 종료'),('isolated','자산별 최신 상태','장비 이름 일치')][i]
 bad=['queued','pending','expired','connected','allowed','released'][i]
 field=['policy','execution','isolation','business_probe','retry','sensor'][i]
 text=['단말에 정책이 적용됐는지','대응 작업이 끝났는지','현행 버전의 격리 정책이 활성 상태인지','일반 업무 접속 시험에서 차단됐는지','신규 업무 연결 시도가 거부됐는지','현재 격리 상태가 유효한지'][i]
 return ('E36-K004','MDE-ISOLATE CSF-CONTAIN',f'콘솔에서 {asset}의 관리 채널이 계속 보입니다. 센서 ep-{i+3}에서 {text} 확인하십시오.',
  [f'현행 버전은 8입니다. {field} 필드에 {state} 값이 기록될 때만 해당 작업 성공으로 처리합니다.',f'09:05 {asset} ep-{i+3} v7 {field}={state}',f'09:06 {asset} ep-{i+30} v8 {field}={state}',f'09:07 {asset} ep-{i+3} v8 {field}={state if arm else bad} control=connected'],
  '요청한 확인 조건을 충족합니다.','해당 시점에 요청한 조건을 충족하지 않습니다.',
  f'ep-{i+3}의 v8 상태는 {field}={state if arm else bad}입니다.',
  rule+'만으로 결론을 낼 수 없습니다. 보안 관리 통신은 격리 시에도 유지될 수 있습니다.',
  f'다른 경로까지 차단됐는지는 {check} 및 독립 네트워크 센서로 확인합니다.')

def applied_pairs(out):
 for j in [4,8,17,20,26,35]:
  for arm in (0,1):
   skill,src,intro,lines,y,n,a,b,check=applied(j,arm)
   src=src.split();ids=list(range(1,len(lines)+1))
   q=intro+' 결정적인 값과 판단 조건, 이 자료의 한계 및 추가로 확인할 근거를 적으십시오.'
   result,trap=(y,n) if arm else(n,y)
   criteria=[(3,result[:-1]+' 3점',result,ids,a,src),
    (2,a[:-1]+' 2점',a,ids,'해당 사건의 결정적인 필드를 대조합니다. '+b,src),
    (3,b[:-1]+' 3점',b,ids,'판단의 적용 범위를 정해야 다른 기록과 혼동하지 않습니다. '+a,src),
    (2,check[:-1]+' 2점',check,ids,b+' 판단을 확대할 때 추가 관측이 필요합니다.',src)]
   add(out,prefix(skill),skill[:3],151+2*j+arm,f'POL-{j+1:02}',skill,'EL2','confirmed'if arm else'refuted',q,lines,criteria,trap,a+' '+b,None,src)
