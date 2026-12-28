"""One-feed investigations with multiple lookalike events and a decisive change."""
import random
from .incident_review import clock,js,labels,newset
from .build_review import add,prefix

def desk(j):
 i=j%5;g=j//5
 name=['정산','상담','통합 로그인','기술 지원','협업'][i]
 host=['PAY','CS','AUTH','HELP','DOC'][i]+'-02'
 addr='192.0.2.'+str(37+j);user='svc'+str(85+i)
 oid='R'+str(102+i);uri='/tenant/'+str(29+i)+'/export'
 if g==0:
  kind=[10,3,5,7,2][i];other=[3,10,2,10,5][i]
  code=['원격 데스크톱 로그인','네트워크 로그온','서비스 시작 로그온','잠금 해제','로컬 대화형 로그온'][i]
  src=['W4624-RDP','W4624-NET','W4624-SERVICE','W4624-UNLOCK','W4624-INTER']
  def row(n,t):
   p=[host,user,4624,kind];alt=[host+'-B','temp',4625,other]
   if n is not None:p[n]=alt[n]
   return js(EventRecordID=t,Computer=p[0],TargetUserName=p[1],EventID=p[2],LogonType=p[3],TimeCreated=clock(t%1000),**({'TargetLogonId':hex(t+719)}if p[2]==4624 else{'SubStatus':'0xC000006A'}))
  return ('E33-K003',src+['W4624-WHERE','W4625-BADPWD'],f'{host}의 {user} 계정에서 {code}이 성립한 기록을 찾으십시오.','EventRecordID',row,[host,user,'4624',str(kind)],['컴퓨터','대상 계정','이벤트 번호','로그온 유형'],'접속을 받은 서버와 사용자, 성공 이벤트를 맞춘 뒤 로그온 유형을 분석합니다.','이 계정을 사용한 사람은 인증 장치 및 당직 배정표로 추가 확인합니다.')
 if g==1:
  sub=['0xC000006A','0xC0000064'][i%2]
  err='비밀번호 불일치'if i%2==0 else '잘못된 계정 이름'
  def row(n,t):
   p=[host,user,addr,sub];alt=[host+'-B','batch','192.0.2.8','0xC000006A'if i%2 else'0xC0000064']
   if n is not None:p[n]=alt[n]
   return js(EventRecordID=t,EventID=4625,TimeCreated=clock(t%1000),Computer=p[0],TargetUserName=p[1],IpAddress=p[2],Status='0xC000006D',SubStatus=p[3],LogonType=3)
  return ('E14-K003',['W4625-BADPWD','W4625-NOUSER'],f'{addr}에서 {host}의 {user} 계정에 접근하다가 {err} 때문에 실패한 행을 추리십시오.','EventRecordID',row,[host,user,addr,sub],['대상 장비','로그온 이름','발신지','세부 실패 코드'],'같은 실패 상태 안에서도 SubStatus로 이름 오류와 암호 오류를 구별합니다.','실패만으로 침해나 사용자를 확정할 수 없습니다. 같은 출발지의 성공 기록과 주소 임대를 확인합니다.')
 if g==2:
  rule=['body','regional','partner','automation','upload'][i]
  def row(n,t):
   p=[uri,addr,rule,'POST'];alt=[uri+'/sample','192.0.2.91','Burst','GET']
   if n is not None:p[n]=alt[n]
   return js(timestamp=1794956460000+t*1000,action='BLOCK',terminatingRuleId=p[2],nonTerminatingMatchingRules=[dict(ruleId='Observe',action='COUNT')],httpRequest=dict(requestId=str(t),uri=p[0],clientIp=p[1],httpMethod=p[3]))
  return ('W38-K001',['AWS-REQID','AWS-ACTION','AWS-COUNT'],f'AWS WAF에 남은 {name} 장애 문의입니다. {addr}의 POST {uri} 중 {rule} 종료 규칙에 막힌 요청을 선별하십시오.','requestId',row,[uri,addr,rule,'POST'],['대상 URI','접속지','종료 규칙','메서드'],'차단 요청에서 종료 규칙을 확인합니다. 함께 적힌 Observe의 COUNT는 종료 사유가 될 수 없습니다.','별도 재시도 성공 여부는 원본 서비스의 요청 ID와 업무 원장을 함께 확인합니다.')
 if g==3:
  expected=[202,502,500,200,202][i];wrong=[200,500,502,202,500][i]
  what=['처리 대기 접수','상위 서버 응답 오류','서버 내부 오류','HTTP 요청 성공','비동기 접수'][i]
  src={200:'RFC9110-200',202:'HTTP-202',502:'HTTP-502',500:'HTTP-500'}
  def row(n,t):
   p=[uri,addr,expected,'POST'];alt=[uri+'/check','192.0.2.18',wrong,'GET']
   if n is not None:p[n]=alt[n]
   return f'{p[1]} - - [17/Nov/2026:{clock(t%1000)} +0000] "{p[3]} {p[0]} HTTP/1.1" {p[2]} {560+t%63} rid={t}'
  return ('W10-K001',[src[expected],src[wrong]],f'{name} 접근 기록에서 {addr}의 POST {uri} 중 상태 코드가 {what}에 해당하는 요청을 뽑으십시오.','rid',row,[uri,addr,str(expected),'POST'],['경로','원격 주소','HTTP 상태','요청 메서드'],f'HTTP {expected} 표시는 {what}에 해당합니다. 같은 경로의 다른 메서드와는 구별합니다.','실제 자료 생성 여부는 요청별 비동기 작업 이력과 저장소 생성 감사로 확인합니다.')
 if g==4:
  app=['excel','agent','viewer','bridge','sync'][i]+'.exe'
  guid='g'+str(215+i);port=[443,8443,80,443,9443][i]
  def row(n,t):
   p=[host,guid,addr,port];alt=[host+'-C','g301','203.0.113.48',8080]
   if n is not None:p[n]=alt[n]
   return js(EventRecordID=t,Computer=p[0],UtcTime=clock(t%1000),EventID=3,Image=app,ProcessGuid=p[1],DestinationIp=p[2],DestinationPort=p[3],Initiated=True)
  return ('E29-K001',['SYSMON-NET','SYSMON-GUID'],f'{host}에 여러 {app} 인스턴스가 있습니다. 실행 GUID 별칭 {guid}에서 {addr}:{port}로 시작한 연결을 가려내십시오. GUID는 단말별로 축약했습니다.','EventRecordID',row,[host,guid,addr,str(port)],['단말','실행 GUID','원격지','포트'],'같은 이미지명으로는 실행 주체를 식별할 수 없습니다. GUID와 단말을 함께 비교합니다.','연결 이후의 파일 전송 여부는 프록시 송신 기록과 파일 감사를 대조합니다.')
 if g==5:
  img=['setup.exe','patch.exe','report.exe','batch.exe','restore.exe'][i]
  obj='C:\\ProgramData\\'+img
  def row(n,t):
   p=[host,user,obj,1];alt=[host+'-D','deploy','C:\\Temp\\'+img,11]
   if n is not None:p[n]=alt[n]
   fields={'Image':p[2]}if p[3]==1 else{'TargetFilename':p[2],'Image':'C:\\setup.exe'}
   return js(EventRecordID=t,Computer=p[0],UtcTime=clock(t%1000),User=p[1],EventID=p[3],ProcessGuid=hex(t+170),**fields)
  return ('E08-K005',['SYSMON-CREATE','SYSMON-P1'],f'{host}에서 {user} 권한으로 {obj} 실행 인스턴스가 생성된 근거를 선별하십시오. 설치 파일 저장만 확인된 행은 구별하십시오.','EventRecordID',row,[host,user,obj,'1'],['장비','계정','전체 경로','이벤트 ID'],'이벤트 11은 파일 작성이며 프로세스 생성 증거는 이벤트 1의 Image입니다.','파일 내용과 실행 목적까지 확인하려면 해당 시점의 해시, 서명, 상위 실행 기록을 확보합니다.')
 if g==6:
  obj='svc'+str(i)+'.example.invalid';guid='g'+str(i+639)
  def row(n,t):
   p=[host,guid,obj,0];alt=[host+'-E','g991','docs.example.invalid',9003]
   if n is not None:p[n]=alt[n]
   return js(EventRecordID=t,Computer=p[0],UtcTime=clock(t%1000),EventID=22,ProcessGuid=p[1],QueryName=p[2],QueryStatus=p[3],QueryResults=addr if p[3]==0 else'')
  return ('C04-K004',['SYSMON-DNS','SYSMON-NET'],f'{host}의 실행 {guid}에서 {obj}를 질의해 주소를 얻은 행을 선별하십시오. 이 센서에서는 QueryStatus=0과 비어 있지 않은 결과가 함께 있어야 합니다. 실행 ID는 호스트별 별칭입니다.','EventRecordID',row,[host,guid,obj,'0 및 주소 반환'],['장비','실행 ID','질의 이름','조회 상태'],'이벤트 22의 질의 대상과 결과를 연결해야 합니다. 오류가 난 질의와 성공한 질의를 분리합니다.','실제 접속은 이벤트 3에서 실행 GUID와 반환 주소를 재확인합니다.')
 if g==7:
  def row(n,t):
   p=[user,oid,'PATCH','COMMIT'];alt=['admin','R91','GET','ROLLBACK']
   if n is not None:p[n]=alt[n]
   return f'{clock(t%1000)}Z tx={t} actor={p[0]} object={p[1]} method={p[2]} result={p[3]} changed={int(p[2]=="PATCH"and p[3]=="COMMIT")}'
  return ('W19-K002',['CSF-CORR','CSF-RECORD'],f'{name} 변경 이력에서 {user}의 PATCH로 {oid} 값이 영구 반영된 트랜잭션을 고르십시오. changed는 커밋 뒤 바뀐 행 수입니다.','tx',row,[user,oid,'PATCH','COMMIT 및 changed=1'],['행위 계정','변경 대상','메서드','반영 결과'],'조회나 롤백을 제외하고 변경이 남은 트랜잭션만 집계합니다.','위임에 의한 정상 작업인지는 당시 변경 승인서와 권한 원장으로 판단합니다.')
 if g==8:
  region=['edge-a','edge-b','kr','sg','eu'][i]
  def row(n,t):
   p=[region,uri,'HIT','private'];alt=['test',uri+'/preview','MISS','public']
   if n is not None:p[n]=alt[n]
   return f'{clock(t%1000)}Z {p[0]} "GET {p[1]} HTTP/2" 200 size={t+306} cache={p[2]} stored_cache_control={p[3]} rid={t}'
  return ('W11-K002',['RFC9111-PRIVATE','CACHE-KEY'],f'{region} 공유 캐시 원장에서 {uri}를 처리하며 private 응답을 재사용한 요청을 찾으십시오. HIT는 저장 응답 재사용, MISS는 직접 수신이고 stored_cache_control은 재사용하거나 수신한 응답의 원래 헤더입니다.','rid',row,[region,uri,'HIT','private'],['처리 지점','정확한 URI','캐시 처리','저장 지시'],'공유 캐시가 저장해서는 안 되는 응답인지와 실제 재사용 여부를 구별합니다.','다른 사용자에게 전달됐는지는 응답 객체 소유자와 요청 계정의 인증 이력으로 확인합니다.')
 if g==9:
  token='k'+str(188+i);key='hr-'+str(74+i)
  def row(n,t):
   p=[user,token,key,'allow'];alt=['admin','k999','work-71','deny']
   if n is not None:p[n]=alt[n]
   return js(id=t,at=clock(t%1000),principal=p[0],sid=p[1],object=p[2],decision=p[3],method='GET')
  return ('C18-K003',['GL-AUTHZ','CS-AUTHZREQ'],f'{name} 인가 감사에서 {user}의 세션 {token}으로 {key} 열람이 허가된 요청을 골라내십시오. decision은 인가 엔진의 최종 결정입니다.','id',row,[user,token,key,'allow'],['계정','세션','객체','인가 결과'],'허가 행도 같은 세션과 객체에 대한 결정이어야 합니다. 거절된 재시도는 제외합니다.','실제 열람 여부는 같은 ID의 본문 전송 기록으로 확인합니다.')

def investigations(out):
 for j in range(10):
  task=j*5+[0,1,4,1,3,4,3,1,2,3][j]
  skill,src,intro,key,render,expected,fields,why,limit=desk(task)
  r=random.Random(263700+j)
  rows=[None]*r.randint(1,3)+[0,1,2,3,0,1,2,3,0,1,2,'pivot']
  r.shuffle(rows)
  select=r.randrange(4); keys=sorted(r.sample(range(2000,2600),len(rows)))
  for arm in (0,1):
   choices=[(None if arm else select)if x=='pivot'else x for x in rows]
   log=[render(v,t)for v,t in zip(choices,keys)]
   match=[str(t) for t,v in zip(keys,choices)if v is None]
   contrast=[str(t)for t,v in zip(keys,choices)if v==select]
   dec=f'{key} 기준으로 조건을 충족한 기록은 {labels(match)}입니다.'
   contrast_text=f'{labels(contrast)}의 경우 {fields[select]} 조건({expected[select]})이 맞지 않습니다.'
   q=intro+f' {key} 목록과 선별 근거를 보고하고, 특히 {fields[select]} 조건만 다른 기록을 모두 짚으십시오. 추가로 확인할 자료와 그 이유를 쓰십시오.'
   loc=list(range(1,len(log)+1))
   criteria=[(3,'해당 식별자 전부 '+labels(match)+' 2점, 잘못 포함한 항목 없음 1점',dec,loc,why,src),
    (3,why[:-1]+' 3점',why,loc,'조건을 연결해야 같은 시각대의 다른 작업과 구분됩니다. '+contrast_text,src),
    (2,'반례 '+labels(contrast)+' 1점, 차이 '+fields[select]+' 1점',contrast_text,[n for n,v in enumerate(choices,1)if v==select],why,src),
    (2,limit[:-1]+' 2점',limit,loc,why+' 이 구분을 넘어서는 주장은 다른 기록이 필요합니다.',src)]
   add(out,prefix(skill),skill.split('-')[0],231+2*j+arm,f'FEED-{j+1:02}',skill,'EL3','mixed',q,log,criteria,f'{contrast[0]}도 {fields[select]} 조건을 충족하므로 포함합니다.',why+' '+contrast_text,None,src)
