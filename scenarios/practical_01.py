"""First practical batch. build() returns {item_id: (scenario, facts)}; facts are the computed answer key."""
import json
from .base import KST, UTC, World, after, at, fingerprint

CH='"Chrome/143.0 (Windows NT 10.0)"'
IP='"Safari/19.1 (iPhone)"'

def export_leak():
    """WAF-W10-005: the alert is a failed attack; the leak is elsewhere in the same log."""
    w=World(10005); app=World(1); start=at("2026-12-23 02:10:00")
    def hit(t,ip,req,status,size,ua,rt,rid=None):
        rid=rid or w.hexid()
        w.add(t,f'{ip} - - [{t.strftime("%d/%b/%Y:%H:%M:%S %z")}] "{req} HTTP/1.1" {status} {size} "-" {ua} rt={rt:.3f} rid={rid}')
        return rid
    pay=["%27","1%27%20OR%20%271%27%3D%271","1%27%20AND%201%3D1--%20","1%27%20AND%201%3D2--%20","1%27%20UNION%20SELECT%20NULL--%20",
         "1%27%20UNION%20SELECT%20NULL%2CNULL--%20","1%27%20ORDER%20BY%2010--%20","%27%3BSELECT%20pg_sleep(5)--","1%27)%20OR%20(%271%27%3D%271"]
    for i,p in enumerate(pay):
        hit(after(start,31+i*7),"203.0.113.58",f"GET /search?q={p}",200,5127,'"python-requests/2.32.5"',w.r.uniform(.03,.06))
    owner=2214; empty={1003,1007,1008,1012,1016,1019}; ids=list(range(1001,1021)); victims=[]; total=0
    seq=[owner]+ids
    for i,m in enumerate(seq):
        t=after(start,64+i*11+w.r.randint(0,4)); rows=0 if m in empty else w.r.randint(6,88)
        size=412 if rows==0 else 180+rows*w.r.randint(118,131)
        rid=hit(t,"198.51.100.140",f"GET /account/export?member={m}&fmt=csv",200,size,CH,w.r.uniform(.08,.3))
        app.add(t,json.dumps(dict(ts=t.strftime("%H:%M:%S"),rid=rid,sub=owner,ep="account.export",member=m,rows=rows)))
        if rows and m!=owner: victims.append(m); total+=rows
    for m,ip in ((3107,"192.0.2.31"),(1530,"192.0.2.77"),(2871,"198.51.100.23")):
        t=after(start,w.r.randint(20,290)); rows=w.r.randint(5,40)
        rid=hit(t,ip,f"GET /account/export?member={m}&fmt=csv",200,180+rows*124,CH,.12)
        app.add(t,json.dumps(dict(ts=t.strftime("%H:%M:%S"),rid=rid,sub=m,ep="account.export",member=m,rows=rows)))
    for _ in range(26):
        ip=w.r.choice(["192.0.2.31","192.0.2.77","192.0.2.140","198.51.100.23","198.51.100.90","203.0.113.12"])
        req,st,sz=w.r.choice([("GET /",200,18233),("GET /search?q=keyboard",200,9310),("GET /search?q=usb%20hub",200,7741),("GET /search?q=zzxq",200,5127),
            ("GET /item/5521",200,12044),("POST /cart",302,0),("GET /favicon.ico",404,162),("POST /login",302,0),("GET /account",200,6120)])
        hit(after(start,w.r.randint(0,300)),ip,req,st,sz,CH if ip in("192.0.2.31","192.0.2.77","198.51.100.23") else IP,w.r.uniform(.01,.2))
    alert=dict(rule="CRS-942100 SQL Injection Attack Detected via libinjection",mode="DetectionOnly",src_ip="203.0.113.58",uri="/search",hits=len(pay),first="02:10:31",last="02:11:27",severity="HIGH")
    text="\n".join(["[SIEM 경보]",json.dumps(alert,ensure_ascii=False),"","[nginx access.log, 02:10~02:15 KST. rid는 요청 번호]",*w.lines(),"","[애플리케이션 로그 중 account.export만 추출. sub는 로그인한 회원 번호]",*app.lines(),
        "","[서비스 메모]","- /account/export는 회원이 자기 주문 내역을 내려받는 기능","- WAF는 이번 주까지 DetectionOnly로 운영"])
    return text,dict(attacker="198.51.100.140",account=owner,victims=victims,count=len(victims),rows=total,empty=sorted(empty),requests=len(seq))

def profile_flaw():
    """WAF-W12-005: two authorization flaws in code, with the audit log that shows who used them."""
    code='''class ProfileUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    display_name: str | None = Field(None, max_length=40)
    phone: str | None = Field(None, pattern=r"^01[0-9]-\\d{3,4}-\\d{4}$")
    email: EmailStr | None = None
    grade: Literal["BASIC", "SILVER", "GOLD", "VIP"] | None = None

@app.patch("/api/v2/members/<int:member_id>")
@login_required
def update_member(member_id):
    data = ProfileUpdate.model_validate(request.get_json())
    changes = data.model_dump(exclude_unset=True)
    g.audit = {"target": member_id, "fields": sorted(changes)}
    member = db.session.get(Member, member_id)
    if member is None:
        abort(404)
    if g.user.role == "agent" and member.branch_id != g.user.branch_id:
        abort(403)
    for field, value in changes.items():
        setattr(member, field, value)
    db.session.commit()
    return jsonify(ok=True)'''
    w=World(12005); base=at("2026-12-22 09:00:00")
    def log(sec,event,actor,role,target,fields,status,extra=None):
        t=after(base,sec); d=dict(ts=t.strftime("%m-%dT%H:%M:%S"),event=event,actor=actor,role=role,target=target,fields=fields,status=status)
        d.update(extra or {}); w.add(t,json.dumps(d,ensure_ascii=False))
    own=[(5012,["display_name"]),(6120,["phone"]),(3391,["display_name"]),(8804,["email"]),(4177,["phone","display_name"]),(5120,["email"]),(9013,["display_name"])]
    for i,(m,f) in enumerate(own): log(300+i*2900+w.r.randint(0,900),"member.update",m,"customer",m,f,200)
    for i,(a,b,m,f) in enumerate([("ag-07","B3",4410,["grade"]),("ag-07","B3",4512,["phone"]),("ag-11","B1",6120,["grade"]),("ag-02","B2",7031,["email"])]):
        log(1500+i*5200,"member.update",a,"agent",m,f,200,dict(branch=b))
    log(9100,"member.update","ag-11","agent",4410,["phone"],403,dict(branch="B1"))
    log(20500,"member.update","adm-kwon","admin",5012,["grade"],200)
    victims=[(5877,["email"]),(5878,["email","phone"]),(5880,["email"])]
    for i,(m,f) in enumerate(victims): log(17040+i*38,"member.update",3391,"customer",m,f,200)
    log(17059,"member.update",3391,"customer",5879,["email"],404)
    log(12310,"member.update",7720,"customer",7720,["display_name","grade"],200)
    log(17400,"password.reset.request","-","anonymous",5878,[],200); log(17466,"password.reset.done","-","anonymous",5878,[],200)
    log(17520,"login",5878,"customer",5878,[],200,dict(ip="203.0.113.91")); log(17604,"gift.transfer",5878,"customer",5878,["amount"],200,dict(ip="203.0.113.91",amount=150000))
    log(8800,"password.reset.request","-","anonymous",9013,[],200); log(8870,"password.reset.done","-","anonymous",9013,[],200)
    text="\n".join(["[members.py]",code,"","[역할 정책] customer: 자기 정보의 display_name, phone, email만 수정 / agent: 같은 지점 회원의 모든 항목 수정 / admin: 제한 없음","","[감사 로그 12/22. 응답을 보낸 뒤 공통 미들웨어가 g.audit와 status를 기록]",*w.lines()])
    return text,dict(attacker=3391,victims=[m for m,_ in victims],taken=5878,grade=7720)

def blind_sort():
    """WAF-W13-004: ORDER BY injection leaks a value although every response has 20 rows."""
    w=World(13004); app=World(2); secret="K7Q2"; start=at("2026-12-22 23:40:05"); pid=20811; n=[210]; rows=[]
    def stmt(order,rid): return f"select id, title, created_at from notice where visible = $1 order by {order} limit 20 /* rid={rid} */"
    def go(t,sort,true,shown=None):
        rid=w.hexid(4); proc=pid+w.r.randint(0,3); ms=w.r.randint(100,999)
        rows.append((t,ms,lambda k: f'{t.strftime("%Y-%m-%d %H:%M:%S")}.{ms} KST [{proc}] app_ro@shop LOG:  AUDIT: SESSION,{k},1,READ,SELECT,,,"{stmt(sort,rid)}","t"'))
        app.add(t,f'{t.strftime("%H:%M:%S")} rid={rid} ip={shown or "203.0.113.24"} GET /notices status=200 rows=20 first_id={104 if true else 318}')
    sub="(select code from coupon where id = 9)"
    tests=[(f"length({sub}) = 3",False),(f"length({sub}) = 4",True)]
    guesses={1:"AEK",2:"37",3:"BMQ",4:"012"}
    for pos in range(1,5): tests+=[(f"substr({sub}, {pos}, 1) = '{c}'",secret[pos-1]==c) for c in guesses[pos]]
    for i,(cond,ok) in enumerate(tests): go(after(start,40+i*3+w.r.randint(0,1)),f"case when {cond} then title else created_at::text end",ok)
    for s,ok,sec,ip in (("created_at",False,3,"192.0.2.41"),("title",True,18,"192.0.2.41"),("created_at",False,52,"198.51.100.7"),("created_at",False,77,"192.0.2.90"),("title",True,96,"192.0.2.90"),("created_at",False,104,"192.0.2.12")):
        go(after(start,sec),s,ok,ip)
    for t,ms,line in sorted(rows,key=lambda x:x[:2]): n[0]+=1; w.add(t,line(n[0]))
    text="\n".join(["[PostgreSQL 로그, pgaudit. 마지막 값은 바인딩된 인자]",*w.lines(),"","[애플리케이션 로그. first_id는 응답 첫 줄의 공지 번호]",*app.lines(),"",
        "[자료]","- 공지를 created_at으로 정렬하면 첫 번째는 318번, title로 정렬하면 104번","- app_ro는 shop 스키마의 모든 테이블을 읽을 수 있음","- coupon 9번은 임직원 할인 쿠폰(1회 30만 원, 사용 횟수 제한 없음)","",
        "[개발팀 답변]","\"검색 값은 모두 바인딩합니다. 로그를 봐도 매번 공지 20건만 나갔으니 유출된 자료는 없습니다.\""])
    return text,dict(secret=secret,tests=len(tests),attacker="203.0.113.24")

def auth_night():
    """WAF-W33-002: three attack patterns mixed with ordinary failures."""
    w=World(33002); start=at("2026-12-23 01:00:00"); pick=lambda s:fingerprint("pw:"+s,5)
    def log(sec,ip,fp,user,pw,res,mfa="-",sess="-"):
        t=after(start,sec); w.add(t,f'{t.strftime("%H:%M:%S")} ip={ip} dev={fp} user={user} pw={pick(pw)} pwd={res} mfa={mfa} session={sess}')
    for i in range(11): log(120+i*9,"203.0.113.14","d41c","shin.k",f"guess{i}","FAIL" if i<10 else "LOCKED")
    names=["oh.yj","bae.s","kwon.t","lim.hj","moon.a","seo.jy","ahn.d","yoo.m","jang.w","hong.e","nam.g","ryu.c","song.i","jeon.b","go.r","noh.p","min.k","do.h","cha.y","pyo.l","ha.n","um.z"]
    good={"moon.a":("OK","PASS"),"ryu.c":("OK","TIMEOUT"),"cha.y":("OK","PASS")}
    for i,u in enumerate(names):
        r,m=good.get(u,("FAIL","-")); log(300+i*14+w.r.randint(0,6),f"198.51.100.{w.r.randint(20,220)}","9b07",u,"leak-"+u,r,m,w.hexid(4) if m=="PASS" else "-")
    spray=["baek.j","chung.s","heo.m","im.k","ji.h","kang.d","ku.y","ma.r","park.o","shim.e","son.v","tak.b","woo.c","yang.f"]
    for i,u in enumerate(spray):
        ok=u=="park.o"; log(700+i*31,["203.0.113.77","203.0.113.78"][i%2],"e2aa",u,"Winter2026!","OK" if ok else "FAIL","NONE" if ok else "-",w.hexid(4) if ok else "-")
    for i in range(9): log(60+i*120,"192.0.2.55","77f0","jo.w","old-pw","FAIL")
    for s,p,r in ((410,"typo1","FAIL"),(421,"typo2","FAIL"),(440,"right","OK")): log(s,"192.0.2.10","3c19","kim.s",p,r,"PASS" if r=="OK" else "-",w.hexid(4) if r=="OK" else "-")
    for i,u in enumerate(["lee.a","choi.b","jung.c","yun.d","han.e","gil.f","bang.g"]): log(90+i*150,"192.0.2.10",fingerprint(u,4),u,"own-"+u,"OK","PASS",w.hexid(4))
    text="\n".join(["[인증 서버 로그 12/23 01:00~01:20 KST]","필드: dev=기기 지문, pw=입력한 비밀번호의 단방향 지문(같은 비밀번호면 같은 값), mfa의 NONE=MFA 미적용 계정",*w.lines(),"",
        "[현재 통제]","- 계정당 연속 실패 10회면 10분 잠금","- IP당 1분에 20회 초과 시 차단","- 192.0.2.10은 본사 공용 출구 주소"])
    return text,dict(sessions=["cha.y","moon.a","park.o"],exposed="ryu.c",brute="shin.k",stale="jo.w",dev="9b07",spray_pw=pick("Winter2026!"),spray=len(spray),stuff=len(names))

CRS_HITS = [  # captured from ModSecurity 2.9.7 with CRS 3.3.5 at paranoia level 2
    ('10.8.1.21', '/admin/posts', 'content', [('941320', 'Possible XSS Attack Detected - HTML Tag Handler', '<h1>', 'CRITICAL'), ('942130', 'SQL Injection Attack: SQL Tautology Detected', 'h1>12', 'CRITICAL'), ('942430', 'Restricted SQL Character Anomaly Detection (args): # of special characters exceeded (12)', '<h1>12\\xec\\x9b\\x94 \\xec\\xa0\\x90\\xea\\xb2\\x80 \\xec\\x95\\x88\\xeb\\x82\\xb4</h1>', 'WARNING')]),
    ('10.8.1.21', '/admin/posts', 'content', [('941320', 'Possible XSS Attack Detected - HTML Tag Handler', '<table>', 'CRITICAL'), ('942130', 'SQL Injection Attack: SQL Tautology Detected', 'td>9', 'CRITICAL'), ('942430', 'Restricted SQL Character Anomaly Detection (args): # of special characters exceeded (12)', '<h2>\\xec\\x9a\\x94\\xea\\xb8\\x88\\xed\\x91\\x9c</h2><table><tr', 'WARNING')]),
    ('10.8.1.34', '/admin/posts', 'content', [('941320', 'Possible XSS Attack Detected - HTML Tag Handler', '<p>', 'CRITICAL'), ('942430', 'Restricted SQL Character Anomaly Detection (args): # of special characters exceeded (12)', '<p>\\xeb\\xac\\xb8\\xec\\x9d\\x98\\xea\\xb0\\x80 \\xeb\\xa7\\x8e\\xec\\x9d\\x80 \\xeb\\x82\\xb4\\xec\\x9a\\xa9\\xec\\x9d', 'WARNING')]),
    ('10.8.1.40', '/admin/posts', 'content', [('941310', 'US-ASCII Malformed Encoding XSS Filter - Attack Detected', '\\xbc \\xeb\\xb3\\xb4\\xec\\x84\\xb8\\xec\\x9a\\x94.</p>', 'CRITICAL'), ('941150', 'XSS Filter - Category 5: Disallowed HTML Attributes', 'href=', 'CRITICAL'), ('941320', 'Possible XSS Attack Detected - HTML Tag Handler', '<p>', 'CRITICAL'), ('942260', 'Detects basic SQL authentication bypass attempts 2/3', '\\x22/guide\\x22>\\xec\\x9d\\xb4\\xec\\x9a\\xa9 \\xec\\x95\\x88\\xeb\\x82\\xb4</a', 'CRITICAL'), ('942430', 'Restricted SQL Character Anomaly Detection (args): # of special characters exceeded (12)', '<p>\\xec\\x9e\\x90\\xec\\x84\\xb8\\xed\\x95\\x9c \\xeb\\x82\\xb4\\xec\\x9a\\xa9\\xec\\x9d\\x80 <a hr', 'WARNING')]),
    ('10.8.1.21', '/admin/posts', 'content', [('941310', 'US-ASCII Malformed Encoding XSS Filter - Attack Detected', '\\xbc\\xea\\xb9\\x8c\\xec\\xa7\\x80\\xec\\x9e\\x85\\xeb\\x8b\\x88\\xeb\\x8b\\xa4.</p>', 'CRITICAL'), ('941320', 'Possible XSS Attack Detected - HTML Tag Handler', '<p>', 'CRITICAL')]),
    ('10.8.1.66', '/admin/posts', 'content', [('941100', 'XSS Attack Detected via libinjection', 'XSS data', 'CRITICAL'), ('941120', 'XSS Filter - Category 2: Event Handler Vector', ' onerror=', 'CRITICAL'), ('941160', 'NoScript XSS InjectionChecker: HTML Injection', '<p>\\xf5\\xc0</p><img src=x onerror=', 'CRITICAL'), ('941150', 'XSS Filter - Category 5: Disallowed HTML Attributes', 'src=', 'CRITICAL'), ('941320', 'Possible XSS Attack Detected - HTML Tag Handler', '<p>', 'CRITICAL')]),
    ('10.8.1.34', '/admin/posts', 'title', [('941320', 'Possible XSS Attack Detected - HTML Tag Handler', '<h1>', 'CRITICAL')]),
    ('203.0.113.40', '/api/comments', 'body', [('941320', 'Possible XSS Attack Detected - HTML Tag Handler', '<b>', 'CRITICAL')]),
]

def crs_tuning():
    """WAF-W36-004: tune real false positives without letting a real attack through."""
    w=World(36004); t=at("2026-12-22 10:00:12"); score={"CRITICAL":5,"WARNING":3}; info=[]
    for ip,uri,arg,hits in CRS_HITS:
        t=after(t,w.r.randint(600,1500)); uid="ay4Y"+w.hexid(8); total=sum(score[h[3]] for h in hits)
        head=f'{t.strftime("%m-%d %H:%M:%S")} [client {ip}] ModSecurity: '; tail=f'[uri "{uri}"] [unique_id "{uid}"]'
        for rule,msg,data,sev in hits:
            w.add(t,f'{head}Warning. [id "{rule}"] [msg "{msg}"] [data "Matched Data: {data} found within ARGS:{arg}"] [severity "{sev}"] {tail}')
        w.add(t,f'{head}Access denied with code 403 (phase 2). [id "949110"] [msg "Inbound Anomaly Score Exceeded (Total Score: {total})"] {tail}')
        info.append((ip,uid,total,[h[0] for h in hits]))
    text="\n".join(["[Apache error.log, ModSecurity 2.9.7 + CRS 3.3.5, 편집증 수준 2, 인바운드 임계값 5. 파일 경로와 태그 같은 공통 필드, 일치한 본문의 뒷부분은 줄임]",*w.lines(),"","[담당 부서 답변]",
        "- /admin/posts는 POST로 글을 저장하는 화면. content는 HTML 편집기의 출력이며 h1, h2, p, ul, li, table, a 태그만 정상. 저장하기 전에 서버가 허용 태그만 남김",
        "- /admin/posts의 title과 /api/comments의 body는 일반 글자만 허용","- 10.8.1.21, 10.8.1.34, 10.8.1.40의 편집자는 모두 정상적으로 글을 쓰던 중이었다고 확인",
        "- 10.8.1.66은 편집자 yoon의 PC. yoon은 \"그 시각에 글을 올린 적이 없다\"고 답함","","[운영팀이 올린 변경안. CRS 규칙보다 먼저 불러오는 파일에 추가]",
        'SecRule REQUEST_URI "@beginsWith /admin" "id:10050,phase:2,pass,nolog,ctl:ruleRemoveByTag=attack-xss"'])
    return text,dict(requests=info)

def sigma_events():
    """EDR-E31-001: events to separate with one rule."""
    P=r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"; rows=[
     (1,"PC-014",P,"powershell.exe -NoP -W Hidden -enc SQBFAFgA...",r"C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE","kim"),
     (1,"PC-022",P,"powershell  -w hidden -EncodedCommand SQBFAFgA...",r"C:\Windows\System32\mshta.exe","lee"),
     (1,"PC-031",r"C:\Program Files\PowerShell\7\pwsh.exe","pwsh -WindowStyle hidden -e SQBFAFgA...",r"C:\Windows\explorer.exe","park"),
     (1,"PC-045",P,"POWERSHELL.EXE -WIN HIDDEN -EC SQBFAFgA...",r"D:\tmp\deploy.exe","choi"),
     (0,"SRV-03",P,"powershell.exe -NonInteractive -w hidden -EncodedCommand JABjAGYA...",r"C:\Program Files\CorpDeploy\deploy.exe","SYSTEM"),
     (0,"SRV-04",P,"powershell.exe -NonInteractive -w hidden -EncodedCommand JABjAGYA...",r"C:\Program Files\CorpDeploy\deploy.exe","SYSTEM"),
     (0,"PC-051",P,r"powershell.exe -ExecutionPolicy Bypass -File C:\Tools\inventory.ps1",r"C:\Windows\System32\cmd.exe","adm-oh"),
     (0,"PC-060",P,"powershell.exe -Command Get-Content .\\log.txt -Encoding UTF8",r"C:\Windows\explorer.exe","jung"),
     (0,"PC-061",r"C:\Program Files\PowerShell\7\pwsh.exe","pwsh -NoLogo",r"C:\Program Files\WindowsTerminal\WindowsTerminal.exe","jung"),
     (0,"PC-072",P,r"powershell.exe -W Hidden -File C:\ProgramData\Backup\sync.ps1",r"C:\Windows\System32\svchost.exe","SYSTEM"),
     (0,"PC-080",r"C:\Tools\ffmpeg.exe","ffmpeg -hidden -enc h264 in.mov out.mp4",r"C:\Windows\explorer.exe","seo"),
     (0,"PC-091",r"C:\Windows\System32\cmd.exe","cmd.exe /c echo powershell -w hidden -enc test",r"C:\Windows\explorer.exe","han")]
    w=World(31001); t=at("2026-12-22 09:00:00"); order=rows[:]; w.r.shuffle(order); out=[]; hit=[]
    for i,(bad,h,img,cmd,par,u) in enumerate(order,1):
        t=after(t,w.r.randint(300,2400)); out.append(f'e{i:02} '+json.dumps(dict(UtcTime=t.astimezone(UTC).strftime("%Y-%m-%d %H:%M:%S"),Computer=h,User=u,Image=img,CommandLine=cmd,ParentImage=par),ensure_ascii=False))
        if bad: hit.append(f"e{i:02}")
    text="\n".join(["[Sysmon 이벤트 1을 JSON으로 정리한 표본]",*out,"","[분석가 메모]","- PC-014, PC-022, PC-031, PC-045의 이벤트는 악성으로 확정","- 나머지는 모두 정상으로 확정. C:\\Program Files\\CorpDeploy\\deploy.exe는 회사 배포 도구이며 일반 사용자는 이 폴더에 쓸 수 없음","",
        "[지금 쓰는 규칙]","detection:","  selection:","    Image|endswith: '\\powershell.exe'","    CommandLine|contains|all: ['-enc', 'hidden']","  filter:","    ParentImage|endswith: '\\deploy.exe'","  condition: selection and not filter"])
    return text,dict(hits=hit,events=order)

def build():
    return {"WAF-W10-005":export_leak(),"WAF-W12-005":profile_flaw(),"WAF-W13-004":blind_sort(),"WAF-W33-002":auth_night(),"WAF-W36-004":crs_tuning(),"EDR-E31-001":sigma_events()}
