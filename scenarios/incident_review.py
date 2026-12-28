"""Synthetic incident dossiers. The two arms differ in one operational observation.
All event identifiers, principals, objects and host names are fictional.
"""
import random, json, itertools, math, uuid
from datetime import datetime,timedelta
from collections import defaultdict
from pathlib import Path
P=Path(__file__).resolve().parents[1]
def js(**kw):return json.dumps(kw,ensure_ascii=False,separators=(',',':'))
def labels(values):return ', '.join(sorted(values)) or '없음'
def clock(s):return (datetime(2026,11,18,9,0,0)+timedelta(seconds=s)).strftime('%H:%M:%S')
def newset(r,prefix,n=1):
 return [prefix+str(x) for x in r.sample(range(110,990),n)]
def ids(r,prefix,n):return [prefix+str(x)for x in r.sample(range(10,99),n)]
class File:
 def __init__(self,seed,arm,n):
  self.r=r=random.Random(seed)
  self.change=arm;self.seed=seed;self.n=n
  self.parts=[]; self.facts=[];self.events=iter(newset(r,'EV',185))
  self.names=ids(r,r.choice(['FIN-','OPS-','DEV-','MKT-','LAB-','QA-']),n)
  self.tie=r.randrange(n);self.changed=None
 def section(self,name):
  self.parts.append((name,[]))
 def put(self,idx,line,edit=False):
  k=next(self.events)
  self.parts[idx][1].append((k,line))
  if edit:
   assert self.changed is None
   self.changed=k
  return k
 def fact(self,name,result,basis,links,primary=None):
  assert result in ('yes','no','unknown')
  self.facts.append((name,result,basis,links,primary))
 def done(self):
  assert self.changed
  out=[self.brief]
  for name,ls in self.parts:
   self.r.shuffle(ls);out+=['['+name+']']+[f'{k}  {l}'for k,l in ls]
  self.lines=out
  self.refs={l.split()[0]:i+1 for i,l in enumerate(out)if l.startswith('EV')}
  self.expected={key:sorted(t[0]for t in self.facts if t[1]==key)for key in ('yes','unknown','no')}
  self.expected['proof']=sorted(set(k for _,v,_,_,items in self.facts if v=='yes' for k in items))
  assert all(self.refs[k] for k in self.expected['proof'])
  self.question=(self.ask+'\n작성 대상은 '+labels(x[0]for x in self.facts)+'입니다. 같은 대상에서 한 건이라도 성립하면 확정, 성립 가능성이 남지만 확증이 없으면 보류, 자료로 배제할 수 있으면 제외하십시오. '
   '결론에 확정, 보류, 제외, 증빙 네 항목을 각각 한 줄로 적고 첫 세 줄에 대상 ID를 빠짐없이 나열하십시오. 증빙에는 '+self.proof+'의 EV 번호만 모두 적으십시오. 빈 항목은 없음으로 표시하십시오. '
   '근거에는 대상별로 연결한 기록과 잘못 셀 수 있는 반례를 짚고, 확인의 한계와 추가로 확보할 원본, 시급한 조치와 조치 검증 및 재발 방지책을 인계문으로 작성하십시오.')
  return self
 def pattern(self):
  codes=['hit','off','gap','late','second','other','double','old','partial','other','late','gap','second','old','partial']
  assert 4<=self.n<=len(codes)
  seq=codes[:3]+self.r.sample(codes[3:9],self.n-4);self.r.shuffle(seq);seq.insert(self.tie,'flip')
  return seq
 def configure(self,skill,title,refs,ask,proof,brief,trap,check,first,verify,prevent):
  self.skill,self.title,self.sources,self.ask,self.proof,self.brief,self.trap,self.check,self.first,self.verify,self.prevent=skill,title,refs.split(),ask,proof,brief,trap,check,first,verify,prevent
def transfer(d):
 r=d.r;label=r.choice(['급여대장','법인카드 정산','긴급 연락망','협력사 계약','복지 신청','건강검진 배정','상담 내역','분기 상여','면접 평가','심사 결과'])
 d.configure('W40-K003',label+' 분할 다운로드','RFC9110-RANGES CSF-CORR CSF-MAG',
  '탈취된 공유 링크로 '+label+' 파일의 보호 구간 전체가 외부에 전달됐는지 파일별로 판정하십시오. 일부 바이트 노출도 별도 명시하십시오.',
  '확정 파일의 보호 구간에 실제로 겹치는 해당 링크 전송 영수증 전부(중복 전송 포함)',
  '18일 09시 UTC. 파일별 v7만 조사한다. 미승인 링크의 동일 파일 조각은 합친다. 범위는 0부터 양 끝 포함, 압축 없음. access의 206은 요청 구간이고 edge의 sent는 실제 전송한 앞부분 길이다. sent=?는 0부터 요청 길이까지 가능하다. 표에 없는 전송은 없다.',
  '206과 요청 크기만으로 전송 완료를 확정하면 중단된 응답이나 다른 판본도 노출로 잘못 셉니다.',
  '해당 요청 ID의 전송 완료 원장과 객체 버전별 바이트 위치를 복구합니다.',
  '노출 링크를 회수하고 보호 구간의 일부라도 나간 파일을 통지 검토에 포함합니다.',
  '회수한 링크의 재접속 차단과 정상 소유자의 접근을 함께 시험합니다.',
  '버전별 링크 권한을 분리하고 구간별 실제 송신량을 보존합니다.')
 for h in ['문서 저장소 | 파일, 보호 바이트, 미승인 링크','프록시 access | 요청 ID, 경로, 링크, Range, 상태','edge 전송 원장 | 요청 ID, 본문 바이트']:d.section(h)
 for i,case in enumerate(d.pattern()):
  name='DOC-'+d.names[i].split('-')[1];obj='obj'+str(40+i);token='link-'+str(i+130)
  a=r.randrange(18,80)*10;b=a+r.randrange(4,13)*10-1;m=(a+b)//2;gap=r.randint(1,7)
  src=d.put(0,f'{name} /{obj} v7 restricted={a}-{b} share={token}')
  segments=[(a-15,m,token,7,'ok'),(m+1,b+12,token,7,'ok'),(0,a-1,token,7,'ok')]
  if case=='off':segments[1]=(m+1,b+12,'staff',7,'ok')
  if case=='gap':segments[1]=(*segments[1][:-1],'?')
  if case=='late':segments[1]=(m+2,b+12,token,7,'ok')
  if case=='second':segments[1]=(m-5,b+12,token,7,'ok')
  if case=='other':segments[0]=(a-15,m,token,6,'ok')
  if case=='double':segments[2]=(a,m+1,token,7,'ok')
  if case=='old':segments[2]=(a,b,token,6,'ok')
  if case=='partial':segments[0]=(*segments[0][:-1],'?')
  reqs=[x+'-'+str(i+10) for x in newset(r,'gw-',3)];lo=set();hi=set();docs=[];links=[src];basis=[]
  for u,(start,end,who,ver,sent) in enumerate(segments):
   k=reqs[u];length=end-start+1;active=case=='flip'and u==1
   sent='?' if sent=='?'else length
   if active:sent=(b-start+1 if d.change else b-start-gap+1)
   x=d.put(1,f'{clock(30*i+u)} {k} "GET /{obj}?v={ver} HTTP/2.0" share={who} bytes={start}-{end} 206')
   y=d.put(2,f'{k} sent={sent}',active)
   links.extend([x,y])
   if who!=token or ver!=7:
    basis.append(f'{k}는 다른 링크 또는 버전');continue
   avail=set(range(a,b+1));v=avail.intersection(range(start,end+1))
   if not v:continue
   if sent=='?':hi.update(v);basis.append(f'{k}는 전송량 미상');continue
   v=v.intersection(range(start,start+sent));lo.update(v);hi.update(v)
   if v:docs.append(y);basis.append(f'{k}의 {min(v)}~{max(v)}')
  size=b-a+1;res='yes' if len(lo)==size else 'unknown' if len(hi)==size else 'no'
  d.fact(name,res,' / '.join(basis)+f'로 보호 구간 {size}바이트 중 {len(lo)}~{len(hi)}바이트 전송',links,docs)
 return d.done()
def process(d):
 r=d.r;app=r.choice(['invoice-view','desk-help','doc-open','sign-agent','viewer','mail-link','form-print','photo-edit','preview','sheet-sync'])
 d.configure('E40-K001',app+' 실행 계보','SYSMON-P1 SYSMON-NET SYSMON-GUID CSF-CORR',
  '의심 첨부파일을 연 프로세스 또는 그 하위 프로세스가 단말별로 지정된 외부 중계지에 직접 접속했는지 판정하십시오.',
  '확정에 사용한 해당 연결의 Sysmon 이벤트 3',
  'UTC. 지정한 최초 실행 ID만 조사한다. Sysmon JSON에서 GUID는 같은 값끼리 동일하게 축약했다. ?는 원본 필드 유실이며, 연결 이벤트 3은 TCP 연결 성립을 뜻한다. 생성과 연결 수집은 표시한 공백 외에 완전하다. 동일 PID가 재사용된다.',
  '같은 실행 파일 이름과 PID가 보여도 다른 실행 인스턴스의 통신을 첨부파일에 귀속할 수 없습니다.',
  '원본 Sysmon 1의 ParentProcessGuid와 이벤트 3의 ProcessGuid를 단말별로 복원합니다.',
  '연결이 확인된 단말의 중계지 통신을 제한하고 프로세스 트리와 메모리를 보존합니다.',
  '동일 계보의 후속 통신이 끊겼는지 네트워크 센서와 단말에서 재확인합니다.',
  '관제 규칙에 호스트와 실행 GUID를 함께 쓰고 계보 누락을 감시합니다.')
 for h in ['메일 격리팀 | 원 실행, 지정 중계지','Sysmon/Operational | 프로세스와 종료','Sysmon/Operational | 연결']:d.section(h)
 for i,c in enumerate(d.pattern()):
  host=d.names[i];g,h,j,l,f=newset(r,'p',5);pid=r.randrange(2000,6600,4);dest='203.0.113.'+str(45+i%3)
  base=10+i*30;links=[d.put(0,f'{host} source={g} relay={dest}:443')]
  parent='?'if c in ['gap','partial']else h if c in ('off','other') or (c=='flip'and not d.change)else g
  def log(t,id,**fields):
   return js(Computer=host,UtcTime=clock(base+t),EventID=id,**fields)
  for t,guid,pp,im,proc in [(0,g,'shell',app,pid),(1,h,'svc',app,pid+8),(2,j,parent,'worker',pid+4),(4,l,j,'sync',pid+16),(9,f,h,'sync',pid+16)]:
   links.append(d.put(1,log(t,1,ProcessGuid=guid,ParentProcessGuid=pp,ProcessId=proc,Image=im+'.exe'),t==2 and c=='flip'))
  links.append(d.put(1,log(8,5,ProcessGuid=l,ProcessId=pid+16)))
  targets=[(5,l,pid+16,dest if c not in ('late','second','partial')else '192.0.2.4'),(10,f,pid+16,dest),(11,j,pid+4,dest if c in ('second','double','partial')else '192.0.2.8')]
  proofs=[];unknown=[];notes=[]
  for t,guid,p,ip in targets:
   k=d.put(2,log(t,3,ProcessGuid=guid,ProcessId=p,DestinationIp=ip,DestinationPort=443));links.append(k)
   if ip!=dest:continue
   if guid==f:notes.append(f'{f}는 재사용 PID의 별도 계보')
   elif parent=='?':unknown.append(k);notes.append(f'{j}의 부모 누락')
   elif parent==g:proofs.append(k);notes.append(f'{g}→{j}'+(f'→{l}'if guid==l else '')+f'에서 {ip} 접속')
   else:notes.append(f'{j}의 부모는 {h}')
  d.fact(host,'yes'if proofs else 'unknown'if unknown else'no',', '.join(notes),links,proofs)
 return d.done()
def session(d):
 r=d.r;svc=r.choice(['계약','배차','급여','학자금','지출','권한','연차','지사','청구','구매'])
 d.configure('C06-K004',svc+' 세션 회수','CS-SESSINV TIME-Z CSF-CORR',
  svc+' 서비스의 일괄 세션 회수 후에도 회수 대상 세션으로 비공개 본문이 반환된 계정을 가리십시오.',
  '확정에 해당하는 최종 본문 인도 기록',
  '모든 시각 UTC. 시간 구간은 양 끝 포함이다. 회수 효력 시각부터 발생한 요청을 조사한다. app의 시각은 실제 시각보다 단말별 표기값만큼 빠르다. 발급 세대가 바뀌면 새 세션이다. 같은 sid의 재로그인 세션은 회수 대상에서 뺀다. 본문 인도 원장에 있는 것만 전달됐다.',
  '같은 세션 이름이라도 재발급 세대가 다르면 회수 실패의 증거가 될 수 없습니다.',
  '인증 서버의 세션 세대 이력과 해당 노드의 요청 시각 보정 기록을 대조합니다.',
  '회수 대상 세대를 모든 인증 노드에서 거부하고 후속 발급 토큰도 조사합니다.',
  '이전 세대로 재접근이 거부되고 승인된 새 세대는 정상인지 노드별로 검증합니다.',
  '회수 목록을 노드 사이에서 동기화하고 전파 지연과 시간 오차를 감시합니다.')
 for h in ['인증 원장 | 사용자, 회수 시점, 발급 세대','API 인증 감사 | 요청 시각, 세션, 서버 시계 오차(초)','게이트웨이 | 전송 완료']:d.section(h)
 for i,c in enumerate(d.pattern()):
  name='acct-'+str(int(d.names[i][-2:])+300);sid='s'+str(50+i);rev=r.randint(3,15);start=r.randint(250,1400)
  orig=d.put(0,f'{name} sid={sid} rev={rev} revoked_at={clock(start)}Z')
  links=[orig];accepted=[];possible=[];notes=[];rid0,rid1,rid2=newset(r,'w',3)
  # Prefix the request id with a client-independent sequence.
  for u,(rid,g,delta)in enumerate([(rid0,rev+1,10),(rid1,rev,{'off':-7,'late':-4,'gap':0,'partial':1}.get(c,6)),(rid2,rev,-12 if c!='double'else 8)]):
   key=f'{rid}.{i}';fast=r.randint(2,15)
   if c=='flip'and u==1:delta=2 if d.change else -1
   if c=='other'and u==1:g=rev+1
   body='private'if not (c=='old'and u==1)else'login'
   # app timestamp is a reading. For [fast-2,fast+2], delta bounds are ±2.
   x=d.put(1,f'{clock(start+delta+fast)}Z node=app-{i} req={key} sid={sid} rev={g} fast=[{fast-2},{fast+2}]',c=='flip'and u==1)
   y=d.put(2,f'{key} GET /{i}/detail HTTP/2 200 {body} bytes={r.randint(450,5800)}')
   links.extend([x,y])
   if g!=rev or body!='private':continue
   notes.append(f'{key}는 회수 대비 {delta-2:+}~{delta+2:+}초')
   if delta>=2:accepted.append(y)
   elif delta>=-2:possible.append(y)
  d.fact(name,'yes'if accepted else'unknown'if possible else'no',', '.join(notes)+f', 세대 {rev+1}는 별개',links,accepted)
 return d.done()
def update(d):
 r=d.r;resource=r.choice(['수취 계좌','배송지','휴대전화','복구 주소','결재선','권한 그룹','수령 지점','알림 수신처','세금계산서 주소','공유 대상'])
 d.configure('W40-K001',resource+' 변경 의심','HTTP-202 GL-AUTHZ CSF-CORR',
  'WAF에서 경로 예외를 적용한 시간대에 '+resource+' 변경 요청이 들어왔습니다. 다른 고객의 레코드가 권한 없이 실제 한 번이라도 변경된 대상 계정을 판정하십시오.',
  '확정에 해당하는 무권한 변경의 최종 커밋 증거',
  'UTC. 동일 소유자 또는 해당 대상의 유효한 위임을 받은 주체만 변경 가능하다. 위임은 요청 시각 기준으로 종료 직전까지 유효하다. tx는 DB 노드 안에서만 고유하다. WAL의 applied는 실제 대상 변경 건수이며 ?는 해당 감사란 유실이다. 요청 원장, 위임 목록 및 트랜잭션 목록은 완전하다.',
  '요청이 접수되거나 예외를 거쳤어도 변경이 실제 반영되었는지, 권한이 있었는지 따로 검증해야 합니다.',
  '같은 노드의 트랜잭션 로그 백업과 요청 시각의 위임 원본을 확보합니다.',
  '문제 경로의 수정 권한을 소유자로 제한하고 영향 계정의 변경 전 값을 보존합니다.',
  '소유자와 제삼자의 요청을 각각 재검증하고 변경 이력을 원장과 대조합니다.',
  '쓰기 시점에 대상과 주체를 재검증하고 DB 노드 식별자를 감사 로그에 남깁니다.')
 for h in ['고객 위임장 | 대상, 대리인, 사용 기간','WAF 연계 access | actor, 대상, 상태','API worker | trace, 커넥션','DB change feed | DB, xid, 결과']:d.section(h)
 for i,c in enumerate(d.pattern()):
  acct='cust-'+str(int(d.names[i][-2:])+500)
  proxy='csr'+str(i+51);until=r.randint(400,1900);begin=until-120
  links=[d.put(0,f'{acct} delegate={proxy} [{clock(begin)}, {clock(until)})')]
  yes=[];maybe=[];notes=[]
  for u in range(3):
   a=acct if u==0 else proxy
   xid=600+i*4+u;db=['east','west','south'][(i+u)%3];key=f'q{d.seed%791}{i}{u}'
   tm=until+(-10 if u==0 else (-5 if c=='off'else 0) if u==1 else 11)
   if c=='flip'and u==1:tm=until if d.change else until-1
   state='ROLLBACK'if (u==2 and c not in ('double','second'))or(u==1 and c in ('late','second'))else'COMMIT'
   count=('?'if c in ('gap','partial')else '0'if c in ('other','old')else'1') if u==1 else '1'
   x=d.put(1,f'{clock(tm)} {key} {a} "PATCH /accounts/{acct} HTTP/1.1" 202 89',c=='flip'and u==1)
   y=d.put(2,f'{key} db={db} xid={xid}')
   z=d.put(3,f'{db} xid={xid} {state} applied={count if state=="COMMIT"else "0"}')
   links.extend([x,y,z])
   if a==acct or tm<until:continue
   if state=='COMMIT':
    if count=='1':yes.append(z)
    if count=='?':maybe.append(z)
   if u==1 or state=='COMMIT':notes.append(f'{key}→{db}/{xid} {state} {count if state=="COMMIT"else 0}건')
  links.append(d.put(3,f'archive xid={600+i*4+1} COMMIT applied=1'))
  d.fact(acct,'yes'if yes else'unknown'if maybe else'no',f'위임 종료 {clock(until)} 이후 '+(', '.join(notes)or'롤백만 존재'),links,yes)
 return d.done()
def remote(d):
 r=d.r;obj=r.choice(['보상 자료','상담 이력','연봉 표','거래선 정보','계약 서류','휴가 명단','검수 대장','품질 이력','복리후생 신청','구매 원장'])
 d.configure('E14-K004',obj+' 열람','W4624-WHERE W4624-RDP W4624-NET CSF-CORR',
  '야간 점검용 계정으로 '+obj+'를 원격 데스크톱 로그온 세션에서 읽었는지 사용자별로 분류하십시오. 네트워크 공유로 읽은 경우는 별도입니다.',
  '해당 원격 데스크톱 세션의 보호 파일 읽기를 직접 증명하는 파일 감사 기록',
  '시각 UTC. 각 사용자는 조사 구간 동안 자신에게 배정된 관리 서버 두 대를 쓴다. 재부팅은 없었다. LogonId는 컴퓨터와 부팅 구간 안에서만 유일하다. 파일 서버 에이전트의 read는 실제 읽은 바이트다. ?는 유실 필드로 같은 호스트의 두 후보 모두 가능하다. 조사 파일은 master.csv뿐이며 read 이벤트 수집은 완전하다.',
  '서비스나 네트워크 로그온에서 파일을 열었어도 그 사실만으로 원격 데스크톱 세션의 열람이라고 단정할 수 없습니다.',
  '원격 세션별 원본 TargetLogonId와 파일 에이전트의 부팅 식별자 및 사용자 토큰을 복원합니다.',
  '확정 계정의 원격 세션을 중지하고 공유 계정의 접근 이력을 보존합니다.',
  '문제 로그온이 종료됐는지 확인하고 동일 세션의 추가 읽기가 사라졌는지 대조합니다.',
  '점검 계정의 대화형 로그온 권한을 제한하고 호스트 및 부팅 ID를 함께 보존합니다.')
 for h in ['Windows Security 선택 필드 | 4624','파일 감사 | 성공한 읽기와 미리보기']:d.section(h)
 base=r.randint(0x220,0x799)
 for i,c in enumerate(d.pattern()):
  user='maint-'+d.names[i][-2:];h='VDI'+str(i+31);alt='VDI'+str(i+61);k=hex(base+i*7);other=hex(base+i*7+1)
  links=[]
  for node,lid,typ in [(h,k,10),(h,other,3),(alt,k,3)]:
   links.append(d.put(0,js(Computer=node,EventID=4624,TimeCreated=clock(60+i),TargetUserName=user,TargetLogonId=lid,LogonType=typ)))
  yes=[];maybe=[];notes=[]
  for u in range(3):
   node=alt if u==0 else h;file='preview.csv' if u==2 and c not in ('double','second')else'master.csv'
   lid=other if u==1 and c in ('off','second','other')else '?'if u==1 and c in ('gap','partial') else k
   if c=='flip'and u==1:lid=k if d.change else other
   size=0 if c in ('late','old') and u==1 else r.randint(1,60)*32
   y=d.put(1,f'{clock(260+i*10+u)} {node} user={user} LogonId={lid} name={file} read={size}',c=='flip'and u==1)
   links.append(y)
   if node==alt or file!='master.csv':continue
   notes.append(f'{node}/{lid}의 {size}바이트')
   if size>0 and lid==k:yes.append(y)
   if size>0 and lid=='?':maybe.append(y)
  d.fact(user,'yes'if yes else'unknown'if maybe else'no',f'유형 10은 {h}/{k}, '+', '.join(notes),links,yes)
 return d.done()
def isolate(d):
 r=d.r;env=r.choice(['재무망','상담실','지점망','시험실','물류센터','VDI','정산실','품질팀','고객센터'])
 d.configure('E36-K003',env+' 격리 검증','MDE-ISOLATE CSF-CORR LOG-CLOCK',
  env+'에서 격리가 적용된 뒤에도 허용 범위 밖으로 새 TCP 연결이 성립한 단말을 찾으십시오. 기존 연결과 관리 통신을 구분하십시오.',
  '확정에 해당하는 외부 연결 성립 원장',
  'UTC. 격리 완료 시각부터 해제 직전까지 차단 대상이다. 지정된 보안 관리 채널은 예외다. TCP 원장의 open은 연결 성립 시각이며 last는 마지막 패킷이다. ?는 시작 시각이 지워져 적용 전후 모두 가능하다. 같은 IP도 주소 임대 세대(lease)가 다르면 다른 단말이다.',
  '격리 요청, 정책 적용, 기존 연결의 마지막 패킷은 서로 다른 사건입니다. 허용된 관리 채널도 별도로 구별합니다.',
  '격리 적용 원본과 해당 연결의 최초 핸드셰이크 및 주소 임대 원장을 확인합니다.',
  '예외 밖 연결이 확인된 단말은 네트워크 포트에서도 통신을 제한하되 보안 관리 채널을 확보합니다.',
  '관리 연결을 유지하면서 일반 경로의 신규 연결 실패를 독립 센서로 확인합니다.',
  '격리 검증에 관리 채널 구분과 연결 개시 시각, 임대 세대를 포함합니다.')
 for h in ['자산 인벤토리 | lease는 구간 내 유일','격리 감사 | UTC, 장비 식별자, 상태','네트워크 센서 | 성공한 TCP, 시각 UTC']:d.section(h)
 for i,c in enumerate(d.pattern()):
  name=d.names[i];agent='ep'+str(700+(3*i+2)%17);lease=1800+7*i;ip=f'192.0.2.{51+i}';start=r.randint(600,2800);stop=start+140
  links=[d.put(0,f'{name} {agent} ip={ip} lease={lease} control=198.51.100.18:443')]
  for off,state in [(-20,'requested'),(0,'applied'),(140,'released')]:links.append(d.put(1,f'{clock(start+off)} {agent} {state}'))
  yes=[];maybe=[];notes=[]
  for u in range(4):
   delta=[-9,{'off':-1,'gap':None,'late':140,'old':153,'partial':None}.get(c,35),55,97][u]
   if u==1 and c=='flip':delta=0 if d.change else -1
   port='198.51.100.18:443' if u==2 and c not in ['double','second']else '203.0.113.77:443'
   gen=lease-1 if u==3 or (u==1 and c=='other')else lease
   tm=clock(start+delta)if delta!=None else '?'
   last=clock(start+max(70,(delta or 10)+9))
   if gen!=lease:
    tm=clock(start-480);last=clock(start-460)
   y=d.put(2,f'{ip} lease={gen} peer={port} open={tm} last={last}',u==1 and c=='flip')
   links.append(y)
   if gen!=lease or port.startswith('198.'):continue
   notes.append(tm)
   if delta==None:maybe.append(y)
   elif 0<=delta<140:yes.append(y)
  d.fact(name,'yes'if yes else'unknown'if maybe else'no',f'{agent} 적용 [{clock(start)}, {clock(stop)})과 외부 연결 시작 '+', '.join(notes)+' 대조',links,yes)
 return d.done()
def cache(d):
 r=d.r;resource=r.choice(['성적','신용','의료비','견적','잔액','정산','가족','신청','배송'])
 d.configure('W11-K002',resource+' 캐시 노출','CACHE-KEY RFC9111-PRIVATE CSF-CORR',
  resource+' 조회에서 공유 캐시가 다른 조직 소유의 비공개 본문을 전달한 수신 조직을 판정하십시오. 원본 서버 직접 응답은 별도 조사 중입니다.',
  '확정된 타 조직 본문 인도의 엣지 응답 기록',
  '인증 원장의 조직별 사용자에게 자기 조직 자료만 허용한다. 두 POP의 캐시 일련번호는 별개다. HIT만 캐시 재사용이며 public은 공용 양식, private은 소유 조직 전용이다. payload=0은 본문이 없다. ?는 소유 조직 유실로 어느 조직도 가능하다. 나열된 응답이 전부다.',
  'HTTP 성공이나 같은 URL의 반복은 다른 조직의 본문을 공유했다는 근거가 아닙니다.',
  '엣지의 POP별 원본 캐시 엔트리와 인가 당시의 조직 식별자를 복구합니다.',
  '해당 경로의 공유 캐시를 중지하고 각 POP의 노출 엔트리 사본을 보존한 뒤 폐기합니다.',
  '두 조직으로 같은 URL에 접근해 각 응답의 실제 소유자를 대조합니다.',
  '비공개 응답 저장을 금지하고 인증 조직 간 교차 접근 회귀 시험을 추가합니다.')
 for h in ['인증 프록시 | 조직별 세션 별칭','캐시 사본 | POP, 일련번호, 문서 소유','엣지 access | 최종 응답']:d.section(h)
 orgs=ids(r,'org-',d.n);sids=newset(r,'ss',d.n)
 for i,c in enumerate(d.pattern()):
  name=orgs[i];other=orgs[(i+1)%d.n];seq=411+7*i;sid=sids[i];links=[d.put(0,f'tenant={name} session={sid}')]
  yes=[];maybe=[];notes=[]
  for u in range(4):
   location='icn' if u in (0,2)else 'pus';key=seq+u//2;status='MISS' if u==3 or (u==1 and c=='off')else 'HIT'
   owner=name if u==0 else other
   if u==1:
    if c in ('gap','partial'):owner='?'
    if c=='flip'and not d.change:owner=name
   group='public' if (u==2 and c not in ('double','second'))or(u==1 and c=='other')else'private'
   count=0 if u==1 and c in ('late','second')else 4212+u
   links.append(d.put(1,f'{location}/{key} owner={owner} class={group}',c=='flip'and u==1))
   k=d.put(2,f'{clock(60*i+u)} {sid} GET /me/{i} {location} seq={key} {status} {200 if count else 304} payload={count}');links.append(k)
   if not count or status!='HIT'or group!='private':continue
   notes.append(f'{location}/{key} 소유 {owner}')
   if owner=='?':maybe.append(k)
   elif owner!=name:yes.append(k)
  d.fact(name,'yes'if yes else'unknown'if maybe else'no',f'{sid}에서 실제 수신한 전용 HIT는 '+', '.join(notes),links,yes)
 return d.done()
def handover(d):
 """Add the same containment register to both members of a contrast pair."""
 r=d.r
 names=[t[0]for t in d.facts];r.shuffle(names)
 paths=newset(r,'vpn-',len(names)+3)
 what={'E36-K003':'별도 유지보수 터널','W11-K002':'캐시 관리용 접근 통로','W40-K003':'파일 전송 링크','E40-K001':'원격 관리 터널','E14-K004':'점검용 터널','C06-K004':'대리 로그인 통로','W40-K001':'변경 API 전용 통로'}[d.skill]
 paths=[x.replace('vpn-','path-')for x in paths]
 items={};gate=[];events=[];live=[];why=[];hist=[]
 for i,p in enumerate(paths):
  targets=[names[i%len(names)]]
  if i%3!=0:targets.append(names[(i+2)%len(names)])
  gen=r.randrange(5,25)
  gate.append(f'{p}  version={gen}  targets={",".join(targets)}')
  items[p]=targets
  kind=r.choice(['restored','closed','old','asked','closed','future','failed'])
  t=r.randint(60,430);seq=[(gen,t-43,'open','applied')]
  if kind=='restored':seq+=[(gen,t,'revoke','applied'),(gen,t+5,'open','applied')]
  else:seq.append((gen-int(kind=='old'),t if kind!='future'else 650,'revoke',{'failed':'failed','asked':'queued'}.get(kind,'applied')))
  if i%2==0:seq+=[(gen,t+9,'revoke','queued')]
  for version,time,op,state in seq:
   events.append(f'{clock(3600+time)} {p} v{version} {op} {state}')
  final=max((tm,op)for v,tm,op,st in seq if st=='applied'and v==gen and tm<=600)
  hist.append((p,kind))
  if final[1]=='open'and any(x in d.expected['yes']+d.expected['unknown']for x in targets):
   live.append(p);why.append(f'{p}({",".join(x for x in targets if x not in d.expected["no"])})')
 r.shuffle(gate);r.shuffle(events)
 d.lines+=['[교대 인계 10:10:00 UTC | '+what+'의 현재 버전과 관리 대상, 이 통로의 상태는 앞선 사실 판정과 별개]']+gate+['[접근 제어 감사 | 처리 시각, 경로, 버전, 작업, 처리 상태. 10:12까지 확보한 기록이다. 판정 시각까지 현재 버전에 적용된 마지막 작업만 유효하다]']+events
 d.question=d.question.replace('증빙 네 항목','증빙, 차단 다섯 항목')+' 차단에는 10:10:00 UTC 시점에 확정 또는 보류 대상을 하나라도 관리할 수 있어 즉시 끊어야 할 열린 path ID만 쓰십시오. 이전 버전과 미반영 요청은 효력이 없습니다. 공동 사용 경로는 업무 영향을 줄일 대안도 제시하십시오.'
 d.expected['block']=sorted(live)
 d.recovery='열린 경로와 조치 대상의 연결은 '+(' / '.join(why)if why else '없음')+'입니다. 공유 경로의 정상 사용자는 별도 승인 경로로 옮기고 차단 후 재접속 실패를 대조합니다.'
 d.table=items
 return d
