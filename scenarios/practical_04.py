"""Fourth practical batch: access logs (W10) and distributed systems (W14).
Apache, NGINX virtual host and upstream error records follow runs of Apache 2.4.58 and NGINX 1.24."""
import json
from datetime import timedelta
from .base import World, after, at

HM="%H:%M:%S"
J=lambda **k:json.dumps(k,ensure_ascii=False)

SIZE=8388608
# peer, client, request, first status, final status, %B, %O, %D, %X, Range: values measured on Apache, client and timing changed
DOWNLOADS=[(2,"192.0.2.10","GET /manual.pdf",200,200,SIZE,8388850,803755,"+","-"),(9,"192.0.2.44","GET /manual.pdf",200,200,SIZE,4393205,31001875,"X","-"),(14,"198.51.100.8","HEAD /manual.pdf",200,200,0,242,114,"+","-"),(17,"203.0.113.9","GET /",200,200,13,239,136,"+","-"),
  (45,"192.0.2.44","GET /manual.pdf",206,206,5388608,5388909,702219,"+","bytes=3000000-"),(52,"198.51.100.31","GET /manaul.pdf",404,404,15,248,242,"+","-"),(58,"198.51.100.31","GET /manual.pdf",200,200,SIZE,4333813,22000161,"X","-"),(70,"192.0.2.10","GET /manual.pdf",304,304,0,196,440,"+","-"),
  (81,"192.0.2.71","GET /manual.pdf",206,206,1,284,194,"+","bytes=0-0"),(82,"192.0.2.71","GET /manual.pdf",206,206,4194304,4194611,410220,"+","bytes=0-4194303"),(83,"192.0.2.71","GET /manual.pdf",206,206,4194304,4194618,420731,"+","bytes=4194304-8388607"),(97,"198.51.100.90","GET /manual.pdf",200,200,SIZE,8388850,912031,"+","-")]

def downloads():
    w=World(10001); t0=at("2026-12-22 14:00:00")
    for s,ip,req,a,b,size,out,us,x,rng in DOWNLOADS:
        t=after(t0,s); w.add(t,f'{ip} 10.20.0.5 [{t.strftime("%d/%b/%Y:%H:%M:%S %z")}] "{req} HTTP/1.1" {a} {b} {size} {out} {us} {x} "{rng}"')
    text="\n".join(["[Apache 접근 로그 12/22 14:00]",*w.lines(),"","[설정]",'LogFormat "%a %{c}a %t \\"%r\\" %s %>s %B %O %D %X \\"%{Range}i\\""',"RemoteIPHeader X-Forwarded-For","RemoteIPTrustedProxy 10.20.0.5","","[자료]","- manual.pdf의 크기는 8,388,608바이트","",
        "[기획팀 보고서]","\"상태가 200인 /manual.pdf가 5건이므로 5명이 내려받았고, 전송량은 %B의 합인 33,554,432바이트입니다.\""])
    return text,dict(complete=["192.0.2.10","192.0.2.44","192.0.2.71","198.51.100.90"],sent=sum(r[6] for r in DOWNLOADS if "manual.pdf" in r[2]),b200=sum(r[5] for r in DOWNLOADS if "manual.pdf" in r[2] and r[4]==200))

def upstream_errors():
    w=World(10002); e=World(41); t0=at("2026-12-23 11:00:00"); n=dict()
    def one(sec,path,kind,ip,up):
        t=after(t0,sec); rid=w.hexid(5); n[kind]=n.get(kind,0)+1
        st,ct,rt,by={"ok":(200,"0.001",w.r.uniform(.03,.3),w.r.randint(900,9000)),"refused":(502,"-",.001,166),"timeout":(504,"0.001",30.002,176),"die":(502,"0.001",w.r.uniform(.8,2.4),166),"half":(200,"0.001",w.r.uniform(.5,.9),w.r.randint(20000,60000)),"header":(502,"0.001",.021,166)}[kind]
        w.add(t,f'{t.strftime(HM)} rid={rid} {ip} GET {path} status={st} upstream={up} connect={ct} time={rt:.3f} bytes={by}')
        m={"refused":"connect() failed (111: Connection refused) while connecting to upstream","timeout":"upstream timed out (110: Connection timed out) while reading response header from upstream","die":"upstream prematurely closed connection while reading response header from upstream","half":"upstream prematurely closed connection while reading upstream","header":"upstream sent too big header while reading response header from upstream"}.get(kind)
        if m: e.add(t,f'{t.strftime(HM)} [error] rid={rid} {m}, request: "GET {path}", upstream: "{up}"')
    A,B,R,S="10.3.0.11:8000","10.3.0.12:8000","10.3.0.21:9000","10.3.0.31:7000"; ips=["192.0.2.10","192.0.2.44","198.51.100.8","198.51.100.31","192.0.2.71"]
    for i,s in enumerate(range(5,420,23)): one(s,"/orders",("refused" if 60<=s<=100 else "ok"),ips[i%5],A if i%2 else B)
    for i,s in enumerate((44,130,215,300,390)): one(s,"/reports/monthly",("timeout" if i in(1,2,4) else "ok"),ips[i%5],R)
    for i,s in enumerate((160,205,262,330)): one(s,f"/export/{[12,88,41,90][i]}",("half" if i in(1,3) else "ok"),ips[i],S)
    for s,p in ((175,"/image/resize?w=9000"),(240,"/image/resize?w=9000"),(305,"/image/resize?w=300")): one(s,p,"ok" if p.endswith("=300") else "die",ips[2],"10.3.0.41:7100")
    for s in (190,275): one(s,"/me","header","198.51.100.90",A)
    one(280,"/me","ok","192.0.2.10",A)
    text="\n".join(["[NGINX 접근 로그 12/23 11:00~11:07. time=전체 처리 시간(초), connect=연결에 걸린 시간]",*w.lines(),"","[NGINX 오류 로그]",*e.lines(),"","[자료]","- 11:01:00~11:01:45 주문 서버(10.3.0.11, 12)를 한꺼번에 재시작하며 배포","- proxy_read_timeout 30s, proxy_buffer_size 4k","- /export 응답은 Content-Length를 함께 보냄: 88번 912,004바이트, 90번 744,120바이트","- 이미지 서버의 커널 로그: 11:02:56, 11:04:01 Out of memory: Killed process (resize)","- 198.51.100.90 이용자의 응답에는 실험용 쿠키 23개가 붙음","",
        "[운영팀 메모]","\"11시부터 502가 계속 나옵니다. 배포 때문이니 주문 서버를 이전 버전으로 되돌리겠습니다. 200은 정상이니 볼 필요 없습니다.\""])
    return text,n

SERVERS='''server { listen 80; server_name admin.corp.example.invalid; root /srv/admin; }
server { listen 80; server_name shop.example.invalid www.shop.example.invalid; root /srv/shop; }
server { listen 80; server_name *.shop.example.invalid; root /srv/tenant; }
server { listen 80; server_name ~^api\\d+\\.shop\\.example\\.invalid$; root /srv/api; }
server { listen 127.0.0.1:80; server_name metrics.corp.example.invalid; root /srv/metrics; }'''
# local address, Host -> root that answered on NGINX 1.24
VHOSTS=[("198.51.100.10","shop.example.invalid","shop"),("198.51.100.10","SHOP.example.invalid","shop"),("198.51.100.10","api1.shop.example.invalid","tenant"),("198.51.100.10","kim.shop.example.invalid","tenant"),("198.51.100.10","old.example.invalid","admin"),("198.51.100.10","198.51.100.10","admin"),("198.51.100.10","metrics.corp.example.invalid","admin"),("127.0.0.1","shop.example.invalid","metrics"),("198.51.100.10","admin.corp.example.invalid","admin")]

def vhosts():
    w=World(10003); t0=at("2026-12-23 04:10:00"); size=dict(shop=9120,tenant=4410,admin=6031,metrics=733,api=52)
    src=["192.0.2.10","192.0.2.44","198.51.100.31","192.0.2.71","203.0.113.77","203.0.113.77","203.0.113.77","127.0.0.1","203.0.113.77"]
    for i,((addr,h,root),ip) in enumerate(zip(VHOSTS,src)):
        t=after(t0,7+i*19); st,b=(404,162) if h.startswith("api1") else (200,size[root]); w.add(t,f'{t.strftime(HM)} {ip} server_addr={addr} host="{h}" GET {"/v1/items" if h.startswith("api1") else "/"} {st} {b}')
        if i==7:
            for k in range(1,3): t=after(t0,7+i*19+k*60); w.add(t,f'{t.strftime(HM)} {ip} server_addr={addr} host="{h}" GET / 200 {size[root]}')
    t=after(t0,190); w.add(t,f'{t.strftime(HM)} 203.0.113.77 server_addr=198.51.100.10 host="old.example.invalid" GET /users.html 200 20418')
    text="\n".join(["[NGINX 접근 로그 12/23 04:10. server_addr=연결을 받은 서버 주소, host=요청의 Host 헤더]",*w.lines(),"","[nginx.conf의 server 블록. 이 순서대로 적혀 있음]",SERVERS,"","[첫 화면의 크기]","shop 9120, tenant 4410, api 52, admin 6031, metrics 733","","[자료]","- 관리자 화면은 DNS에 등록하지 않았고 별도 로그인이 없음. \"주소를 아무도 모르니 안전하다\"는 이유로 허용됨","- api1.shop.example.invalid의 고객사는 04:10부터 404가 난다고 신고",
        "- 서버 안의 점검 프로그램이 1분마다 Host: shop.example.invalid로 127.0.0.1에 접속해 200이면 정상으로 봄"])
    return text,dict(rows=VHOSTS)

def clock_window():
    """Edge and backend clocks differ by an unknown constant; each nested request narrows it."""
    true=-0.74; base=at("2026-12-22 10:00:00"); rows=[("r21",0.10,2.10,0.35,1.95),("r22",6.40,6.95,6.44,6.91),("r23",14.02,17.80,14.50,17.10),("r24",25.300,25.420,25.330,25.405),("r25",40.00,43.10,40.90,42.20)]
    f=lambda s:(base+timedelta(seconds=round(s,3))).strftime("%H:%M:%S.%f")[:-3]
    lo,hi=-99,99; out=[]
    for rid,a,b,c,d in rows:
        c2,d2=c+true,d+true; lo=max(lo,d2-b); hi=min(hi,c2-a); out.append((a,f'edge    {rid} start={f(a)} end={f(b)}')); out.append((a+.0001,f'backend {rid} start={f(c2)} end={f(d2)}'))
    disable=30.250; delete=30.900+true
    text="\n".join(["[같은 요청의 두 기록 12/22. 밀리초까지 표시]",*[x for _,x in sorted(out)],"","[판단할 두 사건]",f"edge    관리자 lee의 계정 잠금 적용  {f(disable)}",f"backend 관리자 lee의 세션으로 회원 삭제 실행  {f(delete)}","","[자료]","- 백엔드는 edge가 요청을 보낸 뒤에 시작하고, edge가 끝나기 전에 끝남","- 두 서버의 시계 차이는 이 1분 동안 일정하다고 봄","- 계정 잠금은 edge가 적용하며, 적용된 뒤에는 lee의 요청이 백엔드로 전달되지 않음","","[감사팀 의견]","\"삭제가 30.160초, 잠금이 30.250초이므로 삭제가 먼저입니다. 잠금은 정상으로 동작했습니다.\""])
    d=delete
    return text,dict(lo=round(lo,3),hi=round(hi,3),delete=(round(d-hi,3),round(d-lo,3)),disable=disable)

def deputy():
    w=World(14001); t0=at("2026-12-23 15:20:00"); own={8101:"u-310",8102:"u-310",8145:"u-522",8146:"u-522",8190:"u-077",8205:"u-901"}; bad=[]; n=[0]
    def go(sec,user,inv,ver,spoof=None):
        t=after(t0,sec); n[0]+=1; tr=f"t{w.hexid(4)}"; ok=ver==1 or own[inv]==(spoof or user)
        w.add(t,f'{t.strftime(HM)} trace={tr} gateway  auth=ok sub={user} GET /orders/invoice?id={inv}'+(f' header X-User: {spoof}' if spoof else ''))
        w.add(after(t,.1),f'{t.strftime(HM)} trace={tr} order    authz=allow(로그인한 사용자) -> invoice {"/v1" if ver==1 else "/v2"}/invoices/{inv}')
        w.add(after(t,.2),f'{t.strftime(HM)} trace={tr} invoice  caller=svc-order '+("" if ver==1 else f'x_user={spoof or user} ')+(f'read invoice={inv} -> 200' if ok else 'deny -> 403'))
        w.add(after(t,.3),f'{t.strftime(HM)} trace={tr} gateway  -> {200 if ok else 403}')
        if ok and own[inv]!=user: bad.append((tr,user,inv,own[inv],ver))
    go(3,"u-310",8101,1); go(12,"u-522",8145,2); go(20,"u-310",8145,2); go(27,"u-310",8145,1); go(34,"u-310",8146,1); go(41,"u-901",8205,2); go(49,"u-310",8190,2,"u-077"); go(58,"u-077",8190,1); go(66,"u-310",8205,1)
    code='''# order 서비스
def invoice(req):
    v = "v2" if flag("invoice_v2") else "v1"          # 요청의 일부에 무작위로 적용 중
    headers = {"Authorization": SERVICE_TOKEN}          # svc-order의 토큰
    if v == "v2":
        headers["X-User"] = req.headers.get("X-User", req.user)
    return http.get(f"http://invoice/{v}/invoices/{req.args['id']}", headers=headers)

# invoice 서비스
@app.get("/v1/invoices/<int:n>")
@require_service("svc-order")
def v1(n): return load(n)

@app.get("/v2/invoices/<int:n>")
@require_service("svc-order")
def v2(n):
    inv = load(n)
    return inv if inv.owner == request.headers["X-User"] else abort(403)'''
    text="\n".join(["[분산 추적 로그 12/23 15:20. sub=로그인한 사용자]",*w.lines(),"","[코드]",code,"","[청구서의 주인]",*[f"- {k}: {v}" for k,v in own.items()],"","[order 팀 의견]","\"게이트웨이가 인증하고 invoice 서비스도 호출자를 확인하므로 이중으로 막습니다. v2는 사용자까지 확인하니 v2로 다 옮기면 끝납니다.\""])
    return text,dict(bad=bad)

def async_jobs():
    a=World(14002); q=World(51); d=World(52); t0=at("2026-12-22 18:00:00"); C=lambda s:after(t0,s).strftime(HM)
    jobs=[("j-31","정상","k-901",250),("j-32","형식 오류","k-902",0),("j-33","외부 일시 오류 뒤 성공","k-903",99),("j-34","큐 누락","k-904",120),("j-35","외부 계속 오류","k-905",80),("j-36","처리 중 중단","k-906",300),("j-37","정상","k-907",60)]
    for i,(j,kind,key,n) in enumerate(jobs):
        s=4+i*11; a.add(after(t0,s),f'{C(s)} POST /bulk-coupon key={key} members={n} -> 202 job={j}')
        if kind=="큐 누락": a.add(after(t0,s+.1),f'{C(s)} job={j} publish error: broker timeout (응답은 이미 202로 결정)'); continue
        w=lambda sec,m:q.add(after(t0,s+sec),f'{C(s+sec)} worker job={j} {m}')
        if kind=="정상": w(2,"attempt=1 start"); w(6,"attempt=1 done"); d.add(after(t0,s+6),f"{C(s+6)} coupon_issue key={key} rows={n} committed")
        if kind=="형식 오류": [w(k,f"attempt={m} error=ValidationError: members is empty") for m,k in ((1,2),(2,12),(3,32))]; w(33,"moved to dead-letter")
        if kind.startswith("외부 일시"): w(2,"attempt=1 error=SMS API 503"); w(14,"attempt=2 start"); w(19,"attempt=2 done"); d.add(after(t0,s+19),f"{C(s+19)} coupon_issue key={key} rows={n} committed")
        if kind.startswith("외부 계속"): [w(k,f"attempt={m} error=SMS API 503") for m,k in ((1,2),(2,12),(3,32))]; w(33,"moved to dead-letter")
        if kind=="처리 중 중단": w(2,"attempt=1 start"); d.add(after(t0,s+5),f"{C(s+5)} coupon_issue key={key} rows=200 committed"); w(6,"container killed (OOM), ack 없음"); 
    text="\n".join(["[API 로그 12/22 18:00. 쿠폰 대량 발급 요청]",*a.lines(),"","[작업 처리 로그]",*q.lines(),"","[DB 감사 로그]",*d.lines(),"","[현재 18:10]","- 큐: 대기 0건, 처리 중 0건, dead-letter 2건(j-32, j-35)","- j-36은 재전달되지 않음. 처리 대기 시간이 지나도 다시 보내지 않는 설정(at-most-once)","- worker는 200명씩 나누어 커밋하고, 이미 발급한 회원인지 확인하지 않음. 쿠폰은 회원마다 1장이 정책","- SMS 업체는 18:05에 복구됨. SMS는 커밋 전에 회원 명단을 등록하는 용도이며 발송은 하지 않음","",
        "[운영팀 계획]","\"202를 받은 7건은 모두 접수됐으니 완료로 안내합니다. 혹시 모르니 dead-letter와 완료가 확인되지 않은 작업은 전부 다시 실행하겠습니다.\""])
    return text,dict(done=["j-31","j-33","j-37"],failed=["j-32","j-35"],lost="j-34",partial="j-36",issued=250+99+60+200,missing=120+80+100)

def transform_error():
    w=World(14003); b=World(61); t0=at("2026-12-23 13:00:00"); lim=1048576; n=[0]; bad=[]
    rows=[("GET","/catalog",412300,"gzip",61200,"v7"),("GET","/catalog",1310720,"gzip",98110,"v7"),("GET","/members/7","2210","-",2210,"v7"),("POST","/orders/bulk",1190400,"gzip",80400,"v7"),("GET","/catalog",1048000,"-",1048000,"v7"),("GET","/report","1502000","-",1502000,"v7"),("GET","/catalog",990120,"gzip",402000,"v7"),
      ("GET","/search",880000,"gzip",71000,"v7"),("POST","/orders/bulk",1190400,"gzip",80400,"v7"),("GET","/members/9",2304,"gzip",812,"v7"),("GET","/catalog",1048577,"gzip",92000,"v7"),("POST","/orders/bulk",310200,"-",310200,"v7")]
    for i,(m,p,raw,enc,wire,v) in enumerate(rows):
        t=after(t0,5+i*13); raw=int(raw); rid=w.hexid(5); fail=raw>lim
        w.add(t,f'{t.strftime(HM)} rid={rid} {m} {p} client_status={502 if fail else 200} upstream_status=200 transform={"error" if fail else "ok"} upstream_bytes={wire} encoding={enc}')
        b.add(t,f'{t.strftime(HM)} rid={rid} {m} {p} 200 body_bytes={raw}'+(f' orders_created={48 if raw>lim else 12} batch={"B-77" if raw>lim else "B-78"}' if m=="POST" else ""))
        if fail: bad.append((rid,m,p))
    text="\n".join(["[API 게이트웨이 로그 12/23 13:00. upstream_bytes=백엔드에서 받은 크기]",*w.lines(),"","[백엔드 로그. body_bytes=압축하기 전의 본문 크기]",*b.lines(),"","[자료]","- 게이트웨이의 transform은 백엔드 응답(JSON)에서 내부용 필드를 지우는 단계. 압축된 응답은 풀어서 처리","- 12:40에 게이트웨이를 새 버전으로 올렸고, 변경 내역에는 '변환 버퍼 기본값 변경'이라고만 적혀 있음","- /orders/bulk는 batch 번호가 같아도 요청마다 주문을 새로 만듦","",
        "[담당자들의 의견]","게이트웨이 팀: \"백엔드가 압축해서 보내는 응답이 문제입니다. 압축을 끄면 됩니다.\"","백엔드 팀: \"우리는 모두 200입니다. 13시 이후 실패한 주문은 없습니다.\""])
    return text,dict(limit=(1048000,1048577),fails=len(bad),dup=48)

def pod_evidence():
    text='''[보안 경보 12/23 14:07:40 KST]
Falco: 컨테이너 안에서 셸 실행. pod=shop-7d9f-abcde uid=1f3a node=node-4 image=registry.example.invalid/shop:1.8 proc="sh -c id" parent=java

[지금: 12/23 14:52 KST]
$ kubectl get pod -l app=shop -o wide
NAME              READY  STATUS   AGE  NODE    IMAGE
shop-7d9f-xk2pq   1/1    Running  41m  node-2  registry.example.invalid/shop:1.8
$ kubectl get events --sort-by=.lastTimestamp
14:07:31 Warning Unhealthy  pod/shop-7d9f-abcde  Readiness probe failed
14:11:02 Normal  Killing    pod/shop-7d9f-abcde  Stopping container shop
14:11:05 Normal  Scheduled  pod/shop-7d9f-xk2pq  assigned to node-2
$ kubectl logs shop-7d9f-xk2pq --previous
Error: previous terminated container "shop" not found

[쿠버네티스 감사 로그(중앙 저장소, 90일 보관)]
14:09:12 user=system:serviceaccount:shop:shop-sa verb=list resource=secrets ns=shop code=200 sourceIP=10.244.4.31
14:09:40 user=system:serviceaccount:shop:shop-sa verb=get resource=secrets/db-main ns=shop code=200 sourceIP=10.244.4.31
14:11:01 user=system:serviceaccount:shop:shop-sa verb=delete resource=pods/shop-7d9f-abcde ns=shop code=200 sourceIP=10.244.4.31
14:18:20 user=deploy-bot verb=get resource=pods ns=shop code=200 sourceIP=10.8.0.12

[증거원과 보관 조건]
- 쿠버네티스 이벤트: 1시간 뒤 삭제
- node-4의 컨테이너 디스크와 로그: 종료 후 60분이 지나면 정리 대상. 정리는 매시 정각과 30분에 실행
- 중앙 로그: 12/23 14:00부터 node-4의 수집기가 중단됨(디스크 부족). 다른 노드는 정상
- VPC 흐름 로그: 14일 보관, 10분 단위로 저장. pod의 주소 단위로 기록됨
- 이미지 저장소: 태그를 덮어쓸 수 있음. 배포 도구는 매일 15:30에 shop:1.8을 다시 빌드해 같은 태그로 올림
- db-main: 운영 DB의 계정과 비밀번호. DB 감사 로그는 7일 보관
- shop-7d9f-abcde의 주소는 10.244.4.31

[개발팀 의견]
"새 pod의 로그가 깨끗하고 재시작으로 셸도 사라졌으니 상황은 끝났습니다. 재시작은 상태 점검 실패 때문입니다."'''
    return text,dict(event_expiry=["15:07:31","15:11:02"],disk="15:30",image="15:30",now="14:52")

def redelivery():
    w=World(14005); d=World(71); t0=at("2026-12-22 21:00:00"); C=lambda s:after(t0,s).strftime(HM); n=[4400]; debits=[]
    raw=[]
    def deb(*x): raw.append(x)
    def job(s,key,amt,msg,runs):
        w.add(after(t0,s),f"{C(s)} publish msg={msg} key={key}")
        for i,(st,dur,who,ack) in enumerate(runs,1):
            w.add(after(t0,s+st),f"{C(s+st)} {who} receive msg={msg} attempt={i}"); deb(s+st+dur-1,key,amt,msg,i); w.add(after(t0,s+st+dur),f"{C(s+st+dur)} {who} {'delete ok' if ack else 'delete failed: receipt expired'} msg={msg}")
    job(2,"p-61",30000,"m-01",[(1,4,"w1",1)]); job(10,"p-62",85000,"m-02",[(1,47,"w2",0),(31,12,"w3",1)]); job(18,"p-63",12000,"m-03",[(1,29,"w1",1)]); job(25,"p-64",54000,"m-04",[(1,5,"w3",1)]); job(27,"p-64",54000,"m-05",[(1,5,"w4",1)])
    job(40,"p-65",220000,"m-06",[(1,66,"w4",0),(31,44,"w1",0),(61,9,"w3",1)]); job(72,"p-66",9000,"m-07",[(1,6,"w2",1)])
    for s,key,amt,msg,att in sorted(raw): n[0]+=1; d.add(after(t0,s),f"{C(s)} debit id={n[0]} key={key} amount={amt:,} committed (msg={msg} attempt={att})"); debits.append((n[0],key,amt))
    seen={}; extra=[]
    for i,k,m in sorted(debits):
        if k in seen: extra.append((i,k,m))
        seen.setdefault(k,i)
    code='''def handle(msg):
    if db.query("select 1 from debits where key = %s", [msg.key]):
        return delete(msg)
    result = card.approve(msg.key, msg.amount)     # 보통 3초, 밤 9시에는 최대 90초
    db.insert("debits", key=msg.key, amount=msg.amount)
    delete(msg)'''
    text="\n".join(["[큐와 작업자 로그 12/22 21:00. msg=큐가 붙인 메시지 번호, key=이용자의 출금 요청 번호]",*w.lines(),"","[DB 출금 기록]",*d.lines(),"","[worker.py]",code,"","[설정]","- visibility timeout 30초: 가져간 메시지를 30초 안에 지우지 않으면 다른 작업자가 다시 받음","- 큐는 같은 메시지를 두 번 이상 전달할 수 있음","- 정책: 출금 요청 하나에 출금 한 번","- card.approve는 key가 같으면 카드사에서 한 번만 승인함","- debits에 기록되는 순간 이용자의 예치금에서 빠짐","- debits.key에는 인덱스만 있고 유일성 제약은 없음","",
        "[개발팀 의견]","\"handle이 먼저 중복을 확인하므로 코드는 문제없습니다. 큐가 같은 메시지를 두 번 보낸 것이니 중복 제거가 되는 큐로 바꾸면 됩니다.\""])
    return text,dict(extra=extra,total=sum(m for *_,m in extra))

def build():
    return {"WAF-W10-001":downloads(),"WAF-W10-002":upstream_errors(),"WAF-W10-003":vhosts(),"WAF-W10-004":clock_window(),"WAF-W14-001":deputy(),"WAF-W14-002":async_jobs(),"WAF-W14-003":transform_error(),"WAF-W14-004":pod_evidence(),"WAF-W14-005":redelivery()}
