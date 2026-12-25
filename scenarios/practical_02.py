"""Second practical batch: proxies and caches (W11), sign-in and MFA (W15). build() returns {item_id: (scenario, facts)}."""
import json
from ipaddress import ip_address, ip_network
from .base import World, after, at, fingerprint

HM="%H:%M:%S"
J=lambda **k:json.dumps(k,ensure_ascii=False)

def real_client(peer,xff,trusted):
    """Walk the chain from the right and stop at the first address we do not operate."""
    ip=peer
    for hop in reversed([h.strip() for h in xff.split(",") if h.strip() and h.strip()!="-"]):
        if not any(ip_address(ip) in n for n in trusted): break
        ip=hop
    return ip

def forwarded_chain():
    w=World(11001); t0=at("2026-12-23 21:00:00"); trusted=[ip_network("10.20.0.5/32"),ip_network("203.0.113.0/28")]; rows=[]
    def log(sec,peer,xff,req,status,size,user="-"):
        t=after(t0,sec); app=xff.split(",")[0].strip()
        rows.append((peer,xff,app,req,status)); w.add(t,f'{t.strftime(HM)} peer={peer} xff="{xff}" ip={app} "{req}" {status} {size} user={user}')
    cdn=lambda:f"203.0.113.{w.r.choice([3,4,9])}"
    names=["admin","root","test","kim","lee","park","choi","jung","kang","cho","yoon","jang","lim","han"]
    for i,n in enumerate(names):
        fake=f"{w.r.randint(11,180)}.{w.r.randint(0,255)}.{w.r.randint(0,255)}.{w.r.randint(1,254)}"
        fake=f"198.51.100.{w.r.randint(100,254)}" if i%3 else f"192.0.2.{w.r.randint(100,254)}"
        log(20+i*17,"10.20.0.5",f"{fake}, 198.51.100.77, {cdn()}","POST /login",401,318,n)
    for i,(c,u,st) in enumerate([("192.0.2.30","seo.j",200),("192.0.2.30","ahn.m",401),("192.0.2.30","ahn.m",200),("198.51.100.14","moon.k",200),("192.0.2.88","bae.y",200)]):
        log(35+i*41,"10.20.0.5",(f"172.16.4.{8 if u=='seo.j' else 9}, " if c=="192.0.2.30" else "")+f"{c}, {cdn()}","POST /login",st,318 if st==401 else 96,u)
    for i,(c,r,sz) in enumerate([("192.0.2.88","GET /",18233),("198.51.100.14","GET /orders",7120),("192.0.2.30","GET /orders",6904),("198.51.100.61","GET /",18233)]):
        log(12+i*66,"10.20.0.5",f"{c}, {cdn()}",r,200,sz)
    log(150,"10.20.0.5",f"198.51.100.77, {cdn()}","GET /admin/users",403,162)
    for s,r,sz in ((196,"GET /admin/users",48211),(209,"GET /admin/export?type=members",1904226),(231,"GET /admin/audit",22840)):
        log(s,"192.0.2.66","10.20.0.9",r,200,sz)
    log(244,"10.20.0.5","10.20.31.7","GET /admin/users",200,48211,"ops-jeon")
    att=sum(real_client(p,x,trusted)=="198.51.100.77" and r=="POST /login" for p,x,_,r,_ in rows)
    code='''def client_ip():
    xff = request.headers.get("X-Forwarded-For", request.remote_addr)
    return xff.split(",")[0].strip()

@app.before_request
def guard():
    ip = client_ip()
    if request.path == "/login" and limiter.count(ip, minutes=10) > 10:
        abort(429)
    if request.path.startswith("/admin") and ip_address(ip) not in ip_network("10.20.0.0/16"):
        abort(403)'''
    text="\n".join(["[앱 접근 로그 12/23 21:00~21:05. peer=TCP로 직접 연결한 주소, xff=받은 X-Forwarded-For, ip=앱이 client_ip()로 정한 주소]",*w.lines(),"","[guard.py]",code,"","[구성]",
        "- 외부: 이용자 -> CDN(203.0.113.0/28) -> 로드밸런서(10.20.0.5) -> 앱","- 사내: 관리자 PC(10.20.0.0/16) -> 로드밸런서(10.20.0.5) -> 앱",
        "- CDN과 로드밸런서는 받은 X-Forwarded-For를 지우지 않고, 자기에게 직접 연결한 주소를 맨 뒤에 덧붙임","- 192.0.2.30은 거래처의 공용 주소. 거래처의 프록시가 내부 주소를 xff에 넣음"])
    return text,dict(attempts=att,attacker="198.51.100.77",direct="192.0.2.66",rows=rows,trusted=["10.20.0.5/32","203.0.113.0/28"],code=code)

def cache_deception():
    w=World(11002); o=World(3); t0=at("2026-12-22 10:00:00"); store={}; leaks=[]; kept=[]
    def go(sec,ip,sub,path):
        t=after(t0,sec); rid=w.hexid(6); ext=path.rsplit(".",1)[-1] in("css","js","png"); st,ct,size,cache,age=200,"text/html",0,"-","-"
        hit=store.get(path) if ext else None
        if hit and (t-hit[0]).total_seconds()<600:
            st,ct,size=200,hit[1],hit[2]; cache,age="HIT",int((t-hit[0]).total_seconds())
            if hit[3] and hit[3]!=sub: leaks.append((path,hit[3],ip))
        else:
            cache="EXPIRED" if hit else "MISS" if ext else "-"
            if path.startswith("/static/"): ct,size="text/css",41220
            elif sub is None: st,ct,size=302,"text/html",0
            else: size=6400+sub%700
            o.add(t,f'{t.strftime(HM)} rid={rid} sub={sub or "-"} GET {path} {st} {size} Cache-Control: {"public, max-age=86400" if path.startswith("/static/") else "private, no-store"}')
            if ext and st==200: store[path]=(t,ct,size,None if path.startswith("/static/") else sub)
        w.add(t,f'{t.strftime(HM)} rid={rid} {ip} GET {path} {st} {size} {ct} cache={cache} age={age} cookie={"Y" if sub else "N"}')
    atk="203.0.113.90"
    go(15,atk,4999,"/account/orders"); go(41,atk,4999,"/account/orders/t0.css"); go(58,atk,None,"/account/orders/t0.css")
    go(4,"192.0.2.10",None,"/static/app.css"); go(70,"192.0.2.44",5101,"/static/app.css"); go(66,"192.0.2.44",5101,"/account/orders")
    go(402,"192.0.2.44",5101,"/account/orders/e1.css"); go(431,atk,None,"/account/orders/e1.css")
    go(520,"198.51.100.8",5140,"/account/orders/e2.css"); go(533,"198.51.100.8",5140,"/account/orders"); go(547,atk,None,"/account/orders/e2.css")
    go(610,"198.51.100.31",5177,"/account/orders/e3.css"); go(655,"198.51.100.31",5177,"/static/app.css"); go(1275,atk,None,"/account/orders/e3.css")
    go(700,"192.0.2.71",5203,"/account/orders"); go(711,"192.0.2.71",5203,"/static/app.css"); go(1290,"192.0.2.10",None,"/static/app.css")
    conf='''proxy_cache_key $scheme$host$request_uri;
location ~* \\.(css|js|png)$ {
    proxy_cache site;
    proxy_cache_valid 200 10m;
    proxy_ignore_headers Cache-Control Expires Set-Cookie;
    proxy_pass http://origin;
}
location / { proxy_pass http://origin; }'''
    route='''@app.get("/account/orders", defaults={"rest": ""})
@app.get("/account/orders/<path:rest>")
@login_required
def orders(rest):
    return render_template("orders.html", orders=g.user.orders)'''
    text="\n".join(["[CDN 로그 12/22. cookie=요청에 로그인 쿠키가 있었는지]",*w.lines(),"","[원본 서버 로그. sub=로그인한 회원]",*o.lines(),"","[CDN 설정]",conf,"","[원본 서버의 코드]",route,"",
        "[고객센터 접수]","- 5140: \"모르는 사람에게 '주문 오류 확인' 링크를 받아 눌렀는데 평소와 같은 주문 화면이 나왔다\""])
    return text,dict(leaks=[x for x in leaks if x[1]!=4999],kept=5177,attacker=atk,probe=4999)

def stale_outage():
    w=World(11003); day="2026-12-23 "; T=lambda s:at(day+s)
    pages={"/":(60,600,False,"09:12:31"),"/item/5521":(300,3600,False,"09:10:05"),"/notice":(120,0,True,"09:11:50")}
    down=T("09:12:46"); rows=[]
    def req(s,path,method="GET"):
        t=T(s); up,cache,st="-","-",200; ok=t<down
        if path in pages and method=="GET":
            age,sie,must,stored=pages[path]; a=(t-T(stored)).total_seconds()
            if a<0: up,cache="200","MISS" if a<-600 else "EXPIRED"
            elif a==0: up,cache="200","EXPIRED"
            elif a<=age: cache="HIT"
            elif must or a>age+sie: up,cache,st="503","EXPIRED",503
            else: up,cache="503","STALE"
        elif not ok: up,st="503",503
        else: up="200"
        rows.append((t,method,path,st,up,cache)); w.add(t,f'{t.strftime(HM)} {w.hexid(6)} {method} {path} status={st} cache={cache} upstream_status={up}')
    for s,p in (("09:10:05","/item/5521"),("09:11:50","/notice"),("09:12:02","/item/5521"),("09:12:31","/"),("09:12:35","/notice"),("09:12:44","/"),("09:12:55","/"),("09:13:20","/item/5521"),("09:13:41","/"),("09:14:02","/notice"),("09:14:15","/"),
        ("09:14:40","/item/5521"),("09:15:22","/item/5521"),("09:15:48","/notice"),("09:16:05","/"),("09:16:33","/item/5521"),("09:17:10","/"),("09:17:52","/"),("09:18:20","/item/5521"),("09:18:47","/notice"),("09:19:12","/"),("09:19:40","/item/5521")): req(s,p)
    for s,p,m in (("09:12:20","/api/cart","POST"),("09:12:41","/search?q=mouse","GET"),("09:12:49","/api/cart","POST"),("09:13:30","/search?q=hub","GET"),("09:14:28","/api/cart","POST"),("09:15:59","/api/checkout","POST"),("09:17:31","/search?q=desk","GET"),("09:19:05","/api/checkout","POST")): req(s,p,m)
    late=[r for r in rows if r[0]>=down]
    end={p:after(T(v[3]),v[0]+(0 if v[2] else v[1])).strftime(HM) for p,v in pages.items()}
    text="\n".join(["[엣지 로그 12/23 09:10~09:20. status=이용자가 받은 상태, upstream_status=원본의 상태(-는 원본에 묻지 않음)]",*w.lines(),"","[원본이 보내는 Cache-Control. 원본에 Age는 없음]",
        "- /             max-age=60, stale-if-error=600","- /item/5521    max-age=300, stale-if-error=3600","- /notice       max-age=120, must-revalidate","- /search, /api/*  no-store","- CDN은 원본의 500, 502, 503, 504를 오류로 보고 위 지시를 표준대로 적용","",
        "[09:20 상황실 대화]","모니터링 담당: 1분마다 첫 화면(/)을 여는 점검은 계속 200입니다. 장애 아닙니다.","개발 담당: 매출이 9시 13분부터 0원입니다."])
    return text,dict(end=end,last_ok="09:12:41",down="09:12:49",total=len(late),user5=sum(r[3]>=500 for r in late),up5=sum(r[4]=="503" for r in late),stale=sum(r[5]=="STALE" for r in late))

def double_charge():
    w=World(11004); a=World(4); p=World(5); t0=at("2026-12-22 20:00:00"); orders={}; pays=[]; seq=[700]
    A,B="10.3.0.11:8000","10.3.0.12:8000"
    def charge(t,key,amt):
        seq[0]+=1; pid=f"pg-{seq[0]}"; pays.append((pid,key,amt)); p.add(t,f'{t.strftime(HM)} {pid} order_key={key} 승인 {amt:,}원'); return pid
    def app(t,host,rid,key,pid):
        n="app-a" if host==A else "app-b"
        if key in orders: a.add(t,f'{t.strftime(HM)} {n} rid={rid} UniqueViolation orders.order_key={key} pay_id={pid} -> return 200 exists')
        else: orders[key]=pid; a.add(t,f'{t.strftime(HM)} {n} rid={rid} order committed order_key={key} pay_id={pid}')
    def post(sec,key,amt,mode,ip):
        t=after(t0,sec); rid=w.hexid(5); first,second=(A,B)
        def lb(ups,sts,tms,st):
            e=after(t,sum(tms)); w.add(e,f'{e.strftime(HM)} rid={rid} {ip} POST /api/orders status={st} upstream="{", ".join(ups)}" upstream_status="{", ".join(map(str,sts))}" upstream_time="{", ".join(f"{x:.3f}" for x in tms)}"')
        if mode=="ok": app(after(t,1),first,rid,key,charge(after(t,1),key,amt)); lb([first],[200],[0.812],200)
        if mode=="refused": app(after(t,1),second,rid,key,charge(after(t,1),key,amt)); lb([first,second],[502,200],[0.001,0.774],200)
        if mode=="declined":
            a.add(after(t,6),f'{after(t,6).strftime(HM)} app-a rid={rid} pg.charge timeout order_key={key}, 결제 요청 취소 확인, 주문 저장 안 함'); app(after(t,6),second,rid,key,charge(after(t,6),key,amt)); lb([first,second],[504,200],[5.001,0.903],200)
        if mode in("double","both"):
            pa=charge(after(t,4),key,amt); pb=charge(after(t,6),key,amt); app(after(t,7),first,rid,key,pa); app(after(t,8 if mode=="double" else 11),second,rid,key,pb)
            lb([first,second],[504,200] if mode=="double" else [504,504],[5.001,2.911] if mode=="double" else [5.001,5.001],200 if mode=="double" else 504)
    post(4,"k-1041",39000,"ok","192.0.2.10"); post(21,"k-1042",128000,"double","192.0.2.44"); post(47,"k-1043",15900,"refused","198.51.100.8"); post(66,"k-1044",72000,"declined","198.51.100.31")
    post(90,"k-1045",54500,"double","192.0.2.71"); post(124,"k-1046",210000,"both","192.0.2.15"); post(141,"k-1047",210000,"ok","192.0.2.15"); post(160,"k-1048",8800,"ok","198.51.100.90")
    t=after(t0,111); w.add(t,f'{t.strftime(HM)} rid={w.hexid(5)} 192.0.2.71 GET /api/orders status=200 upstream="{A}, {B}" upstream_status="504, 200" upstream_time="5.001, 0.031"')
    extra=[(i,k,m) for i,k,m in pays if orders.get(k)!=i]
    conf='''upstream orders { server 10.3.0.11:8000; server 10.3.0.12:8000 backup; }
location /api/ {
    proxy_read_timeout 5s;
    proxy_next_upstream error timeout non_idempotent;
    proxy_pass http://orders;
}'''
    code='''def create_order(req):
    pay = pg.charge(req.card_token, req.amount)      # 결제 대행사 승인, 제한 시간 30초
    try:
        db.insert("orders", order_key=req.order_key, pay_id=pay.id)   # order_key는 UNIQUE
    except UniqueViolation:
        return {"status": "exists"}, 200
    return {"status": "created"}, 200'''
    text="\n".join(["[로드밸런서(NGINX) 로그 12/22 20:00~20:03. 응답이 끝난 시각에 기록]",*w.lines(),"","[앱 로그]",*a.lines(),"","[결제 대행사 승인 내역]",*p.lines(),"","[NGINX 설정]",conf,"","[orders.py]",code,"",
        "[개발팀 의견]","\"order_key가 UNIQUE라서 재시도가 일어나도 주문은 하나만 저장됩니다. 중복 피해는 없습니다.\"","[고객센터 접수]","192.0.2.15 이용자: \"주문 오류가 나서 다시 눌렀다. 문자로 승인이 여러 번 왔다\""])
    return text,dict(extra=extra,refund=sum(m for *_,m in extra),check="k-1047",orders=orders)

def shared_cache_session():
    """Simulates a cache that ignores users and replays Set-Cookie, with a real cookie jar per browser."""
    w=World(11005); o=World(6); t0=at("2026-12-23 14:00:00"); sess={}; jar={}; cached=None; seen=[]; acts=[]; n=[0]
    def new(sub): n[0]+=1; s="s"+fingerprint(f"sess{sub}{n[0]}",5); sess[s]=sub; return s
    ips={6001:"192.0.2.10",6022:"192.0.2.44",6035:"198.51.100.8",6048:"198.51.100.31",6057:"192.0.2.71",6063:"203.0.113.12"}
    for m in ips: jar[m]=new(m)
    def go(sec,who,method,path):
        nonlocal cached
        t=after(t0,sec); sid=jar[who]; rid=w.hexid(5); ck=age="-"; setc="-"; st=200
        if path=="/mypage" and sec>=120:
            if cached and (t-cached[0]).total_seconds()<60:
                ck,age,setc="HIT",int((t-cached[0]).total_seconds()),cached[2]
                if cached[1]!=who: seen.append((who,cached[1]))
                jar[who]=setc
            else:
                ck="EXPIRED" if cached else "MISS"; sub=sess[sid]; setc=new(sub); jar[who]=setc; cached=(t,sub,setc)
                o.add(t,f'{t.strftime(HM)} rid={rid} sid={sid} sub={sub} GET /mypage 200 Cache-Control: private  Set-Cookie: sid={setc}')
                if sub!=who: seen.append((who,sub))
        else:
            sub=sess[sid]; extra=""
            if path=="/mypage": setc=new(sub); jar[who]=setc; extra=f" Cache-Control: private  Set-Cookie: sid={setc}"
            if method=="POST": extra=f" {path.split('/')[-1]} committed"; acts.append((who,sub,path,rid))
            o.add(t,f'{t.strftime(HM)} rid={rid} sid={sid} sub={sub} {method} {path} 200{extra}')
        w.add(t,f'{t.strftime(HM)} rid={rid} {ips[who]} {method} {path} {st} cache={ck} age={age} req_sid={sid} set_sid={setc}')
    for s,m,me,pa in ((20,6048,"GET","/mypage"),(48,6057,"GET","/mypage"),(133,6001,"GET","/mypage"),(150,6022,"GET","/mypage"),(171,6035,"GET","/mypage"),(176,6022,"POST","/api/orders"),(188,6001,"POST","/api/orders"),
        (204,6048,"GET","/mypage"),(229,6057,"GET","/mypage"),(240,6057,"POST","/api/address"),(251,6035,"GET","/items/77"),(262,6048,"POST","/api/orders"),(290,6063,"GET","/items/12"),(301,6063,"POST","/api/orders"),(320,6035,"GET","/mypage"),(333,6063,"GET","/mypage"),(346,6063,"POST","/api/coupon")): go(s,m,me,pa)
    conf='''# 14:02:00 배포. 마이페이지 응답이 느려서 추가
location = /mypage {
    proxy_cache site;
    proxy_cache_key $scheme$host$uri;
    proxy_cache_valid 200 60s;
    proxy_ignore_headers Cache-Control Set-Cookie;
    proxy_pass http://origin;
}'''
    wrong=[x for x in acts if x[0]!=x[1]]
    text="\n".join(["[CDN 로그 12/23 14:00~14:06. sid는 세션 값의 지문, set_sid는 응답에 담긴 새 세션]",*w.lines(),"","[원본 서버 로그. sub=세션의 회원]",*o.lines(),"","[CDN 설정 변경]",conf,"",
        "[자료]","- 배포 전 이용자와 주소: "+", ".join(f"{m}={i}" for m,i in ips.items()),"- 마이페이지에는 이름, 주소, 전화번호, 최근 주문이 나옴","- 원본은 마이페이지를 열 때마다 새 세션 값을 발급하며, 예전 값과 새 값이 모두 30일 동안 유효함","- 14:06에 CDN 설정을 되돌림. 세션은 아직 그대로임"])
    return text,dict(seen=sorted(set(seen)),wrong=wrong,owners=sorted({b for _,b in seen}))

def login_oracle():
    w=World(15001); t0=at("2026-12-24 03:10:00"); atk="198.51.100.120"; ok=0
    users=["admin","test","kim.s","lee.a","park.o","choi.b","jang.w","ryu.c","song.i","han.e","guest","oper","yun.d","bae.s","root","noh.p","webmaster","do.h","sales","cha.y"]; real={"kim.s","jang.w","ryu.c","yun.d","noh.p","do.h"}
    def log(sec,ip,u,size,rt,ua):
        t=after(t0,sec); w.add(t,f'{t.strftime(HM)} {ip} "POST /login" 200 {size} rt={rt:.3f} user={u} ua={ua}')
    for i,u in enumerate(users): log(5+i*2,atk,u,1874,w.r.uniform(.281,.334) if u in real else w.r.uniform(.006,.014),"python-requests/2.32.5")
    k=0
    for j in range(3):
        for u in sorted(real):
            win=j==2 and u=="jang.w"; log(60+k*3,atk,u,17 if win else 1874,w.r.uniform(.281,.334),"python-requests/2.32.5"); k+=1; ok+=win
    for s,ip,u,win in ((22,"192.0.2.10","moon.a",1),(37,"192.0.2.44","seo.jy",0),(49,"192.0.2.44","seo.jy",1),(83,"192.0.2.71","ahn.d",1),(97,"198.51.100.8","yoomin",0),(110,"198.51.100.8","yoo.m",1)):
        log(s,ip,u,17 if win else 1874,.009 if u=="yoomin" else w.r.uniform(.285,.33),"Chrome/143.0"); ok+=win
    code='''@app.post("/login")
def login():
    user = db.find_user(request.form["user"])
    if user is None:
        return render_template("login.html", error="아이디 또는 비밀번호가 맞지 않습니다")
    if not bcrypt.checkpw(request.form["pw"].encode(), user.pw_hash):
        return render_template("login.html", error="아이디 또는 비밀번호가 맞지 않습니다")
    session["uid"] = user.id
    return jsonify(next="/home")'''
    total=len(w.events)
    text="\n".join(["[접근 로그 12/24 03:10. rt=처리 시간(초)]",*w.lines(),"","[login.py]",code,"","[관제 화면]",f"로그인 시도 {total}건, 성공 {total}건(상태 200 기준), 성공률 100%","","[개발팀 의견]","\"없는 아이디와 틀린 비밀번호에 같은 문구를 보여주므로 아이디가 있는지는 알 수 없습니다.\""])
    return text,dict(total=total,ok=ok,known=sorted(real),taken="jang.w",attacker=atk)

def lock_bypass():
    w=World(15002); t0=at("2026-12-23 04:00:00"); cnt={}; tries=0
    def log(sec,ip,u,good=False):
        nonlocal tries
        t=after(t0,sec); c=cnt.get(u,0)
        if c>=5: r="LOCKED"; h="-"
        else:
            h="checked"; r="OK" if good else "FAIL"; cnt[u]=0 if good else c+1
        w.add(t,f'{t.strftime(HM)} ip={ip} user="{u}" pw_check={h} result={r} counter={cnt[u]}'); return h=="checked"
    atk="203.0.113.61"; forms=["seo.jy","Seo.jy","SEO.JY","seo.JY"]; s=10
    for f in forms:
        for _ in range(5 if f!="seo.JY" else 4): tries+=log(s,atk,f); s+=6
        if f=="seo.jy": log(s,atk,f); s+=6
    tries+=log(s,atk,"seo.JY",True)
    s=30
    for u in ("cs-01","cs-02","cs-03","cs-04","cs-05","cs-06"):
        for _ in range(6): log(s,"198.51.100.200",u); s+=1
        s+=9
    log(70,"192.0.2.10","ahn.d"); log(84,"192.0.2.10","ahn.d",True); log(150,"192.0.2.33","cs-03"); log(163,"192.0.2.33","cs-03"); log(120,"192.0.2.44","moon.a",True)
    code='''MAX_FAIL = 5                      # 5회 실패하면 30분 잠금

def login(name, pw):
    key = "fail:" + name
    if int(redis.get(key) or 0) >= MAX_FAIL:
        return "LOCKED"
    user = db.query("select * from users where lower(name) = lower(%s)", [name])
    if user and bcrypt.checkpw(pw, user.pw_hash):
        redis.delete(key)
        return "OK"
    redis.incr(key); redis.expire(key, 1800)
    return "FAIL"'''
    text="\n".join(["[로그인 로그 12/23 04:00~04:03. counter=처리 뒤의 실패 횟수]",*w.lines(),"","[auth.py]",code,"","[자료]","- cs-01~cs-06은 고객센터 상담원 계정. 192.0.2.33은 고객센터 사무실","- 고객센터는 04:01부터 상담원이 로그인하지 못한다고 신고","",
        "[보안팀 메모]","\"5회 잠금이 있으므로 한 계정에 30분 동안 시험할 수 있는 비밀번호는 5개뿐이다.\""])
    return text,dict(checked=tries,forms=len(forms),variants=2**5,per_window=5*2**5,taken="seo.jy",locked=6)

def mfa_paths():
    w=World(15003); t0=at("2026-12-22 08:30:00")
    def e(sec,user,ev,ip="-",**k):
        t=after(t0,sec); w.add(t,J(ts=t.strftime(HM),user=user,event=ev,ip=ip,**k))
    # fatigue, then approval
    for i in range(7):
        s=30+i*48; e(s,"baek.j","password",ip="203.0.113.88",result="ok"); e(s+1,"baek.j","push_sent",ip="203.0.113.88")
        if i<6: e(s+[9,14,30,30,8,30][i],"baek.j","push_result",result=["denied","denied","timeout","timeout","denied","timeout"][i])
        else: e(s+11,"baek.j","push_result",result="approved"); e(s+12,"baek.j","session_issued",ip="203.0.113.88",sid="7c1e")
    # relayed OTP
    e(140,"ku.y","password",ip="198.51.100.140",result="ok"); e(141,"ku.y","otp_prompt",ip="198.51.100.140"); e(163,"ku.y","otp",ip="198.51.100.140",result="ok"); e(163,"ku.y","session_issued",ip="198.51.100.140",sid="a90b")
    e(171,"ku.y","api_read",ip="198.51.100.140",sid="a90b",path="/mail/search?q=invoice"); 
    # timeout only
    e(210,"shim.e","password",ip="203.0.113.88",result="ok"); e(211,"shim.e","push_sent",ip="203.0.113.88"); e(241,"shim.e","push_result",result="timeout")
    # legit retry
    e(95,"woo.c","password",ip="192.0.2.21",result="ok"); e(96,"woo.c","push_sent",ip="192.0.2.21"); e(126,"woo.c","push_result",result="timeout")
    e(152,"woo.c","password",ip="192.0.2.21",result="ok"); e(153,"woo.c","push_sent",ip="192.0.2.21"); e(158,"woo.c","push_result",result="approved"); e(159,"woo.c","session_issued",ip="192.0.2.21",sid="3f02")
    # security key refuses the fake site
    e(188,"tak.b","password",ip="198.51.100.140",result="ok"); e(189,"tak.b","webauthn_challenge",ip="198.51.100.140"); e(219,"tak.b","webauthn_result",result="error",detail="no assertion received")
    e(260,"son.v","password",ip="192.0.2.21",result="ok"); e(261,"son.v","webauthn_challenge",ip="192.0.2.21"); e(264,"son.v","webauthn_result",result="ok",rp_id="login.example.invalid"); e(264,"son.v","session_issued",ip="192.0.2.21",sid="b771")
    text="\n".join(["[인증 서버 로그 12/22 08:30~08:36]",*w.lines(),"","[자료]","- 192.0.2.21은 본사 출구 주소. 203.0.113.88과 198.51.100.140은 회사와 관계없는 서버 임대 업체의 주소","- 푸시 알림은 승인과 거부 버튼만 보여주며 번호를 맞추는 기능은 꺼져 있음",
        "- 08:32에 ku.y와 tak.b가 \"급여 명세 확인\" 메일의 링크를 눌렀음. 링크 주소는 login-example.invalid","- baek.j의 답변: \"알림이 계속 와서 시스템 오류인 줄 알고 마지막에 승인을 눌렀다\"","- woo.c의 답변: \"휴대전화를 책상에 두고 와서 한 번 놓쳤다\"","",
        "[인증 운영팀 의견]","\"외부에서 비밀번호를 맞힌 시도는 MFA가 모두 막았습니다. 세션이 나간 사람은 본인이 인증한 것입니다.\""])
    return text,dict(taken={"baek.j":"7c1e","ku.y":"a90b"},exposed=["shim.e","tak.b"],normal=["woo.c","son.v"],pushes=7)

def stolen_session():
    w=World(15004); t0=at("2026-12-23 09:00:00"); mine="192.0.2.21"; bad="203.0.113.140"; cnt=dict(before=0,after=0)
    def e(sec,src,**k):
        t=after(t0,sec); w.add(t,f"{t.strftime(HM)} {src:<5} "+J(**k))
    e(62,"idp",event="signin",user="jeon.h",ip=mine,device="PC-114",mfa="webauthn ok",sid="S-41a7"); e(75,"drive",sid="S-41a7",ip=mine,ua="Chrome/143 Windows",action="list",path="/팀/영업"); e(410,"drive",sid="S-41a7",ip=mine,ua="Chrome/143 Windows",action="download",path="/팀/영업/12월계획.pptx")
    e(1980,"edr",host="PC-114",user="jeon.h",event="file_read",process="notepad_helper.exe",path=r"...\Chrome\User Data\Default\Network\Cookies",verdict="detected, not blocked")
    e(2231,"drive",sid="S-41a7",ip=bad,ua="Chrome/141 Linux",action="list",path="/팀"); docs=["계약/A사_단가.xlsx","계약/B사_단가.xlsx","계약/C사_단가.xlsx","고객/연락처_전체.csv"]
    for i,d in enumerate(docs): e(2260+i*17,"drive",sid="S-41a7",ip=bad,ua="Chrome/141 Linux",action="download",path="/팀/"+d); cnt["before"]+=1
    e(2350,"drive",sid="S-41a7",ip=mine,ua="Chrome/143 Windows",action="open",path="/팀/영업/12월계획.pptx")
    e(2412,"idp",event="authenticator_added",user="jeon.h",sid="S-41a7",ip=bad,type="totp",id="auth-88"); e(2475,"drive",sid="S-41a7",ip=bad,ua="Chrome/141 Linux",action="api_token_created",token="tk-5d",scope="files.read",expires="2027-12-23")
    e(3300,"desk",ticket="H-2091",note="jeon.h 본인 신고: 등록하지 않은 인증 앱이 보인다"); e(4210,"idp",event="password_reset",user="jeon.h",by="helpdesk"); e(4260,"desk",ticket="H-2091",note="비밀번호 재설정 완료, 조치 종료")
    e(4395,"idp",event="signin",user="jeon.h",ip=mine,device="PC-114",mfa="webauthn ok",sid="S-7be0")
    for s,p in ((4822,"인사/평가표_2026.xlsx"),(4851,"인사/연봉조정안.xlsx")): e(s,"drive",sid="S-41a7",ip=bad,ua="Chrome/141 Linux",action="download",path="/팀/"+p); cnt["after"]+=1
    e(6010,"drive",token="tk-5d",ip="198.51.100.77",ua="python-requests/2.32.5",action="download",path="/팀/재무/12월마감.xlsx"); cnt["after"]+=1
    e(6120,"drive",sid="S-7be0",ip=mine,ua="Chrome/143 Windows",action="list",path="/팀/영업")
    text="\n".join(["[통합 로그 12/23 09:00~10:45. idp=인증 서버, drive=사내 문서함, edr=PC 보안, desk=헬프데스크]",*w.lines(),"","[자료]","- jeon.h는 하루 종일 본사(192.0.2.21)에서 PC-114만 사용","- 문서함의 세션은 로그인 뒤 12시간 유효. 비밀번호를 바꿔도 기존 세션과 API 토큰은 그대로 유지",
        "- 인증 앱(totp)만으로도 로그인의 두 번째 단계를 통과할 수 있음","","[헬프데스크 의견]","\"보안 키로 로그인했는데도 뚫렸으니 보안 키가 복제됐습니다. 비밀번호를 바꿨으니 이제 안전합니다.\""])
    return text,dict(total=cnt["before"]+cnt["after"],**cnt,sid="S-41a7",token="tk-5d",auth="auth-88")

def evaluate(policy,s):
    """The sign-in rule engine described in the scenario: MFA unless any skip rule matches."""
    if s["account"] in policy["exclude_accounts"]: return "exclude_accounts"
    if s["client"] in policy["exclude_clients"]: return "exclude_clients"
    if any(ip_address(s["ip"]) in ip_network(n) for n in policy["trusted_networks"]): return "trusted_networks"
    if s["remembered_days"] is not None and s["remembered_days"]<=policy["remember_device_days"]: return "remember_device_days"
    return None

def mfa_policy():
    policy=dict(name="admin-mfa",applies_to="role:admin",require="mfa",exclude_accounts=["bg-01","svc-backup","adm-noh"],exclude_clients=["imap","legacy-api"],trusted_networks=["192.0.2.0/28","198.51.100.0/22"],remember_device_days=90)
    rows=[("09:02:11","adm-kwon","192.0.2.5","browser",None,"PC-201"),("10:18:40","adm-ha","203.0.113.50","browser",None,"PC-233"),("11:41:09","adm-noh","203.0.113.77","browser",None,"미등록"),("13:05:33","adm-seo","198.51.101.9","browser",None,"미등록"),
      ("14:22:57","adm-kwon","203.0.113.18","legacy-api",None,"-"),("15:10:02","adm-lim","203.0.113.64","browser",71,"NB-077"),("16:44:20","svc-backup","192.0.2.9","browser",None,"PC-201"),("17:30:45","adm-ha","203.0.113.50","browser",None,"PC-233"),("18:12:08","adm-lim","203.0.113.65","browser",103,"NB-077")]
    out=[]; why={}
    for ts,a,ip,c,d,dev in rows:
        s=dict(account=a,ip=ip,client=c,remembered_days=d); r=evaluate(policy,s); why[ts]=r
        out.append(J(ts=ts,account=a,ip=ip,client=c,device=dev,remembered_days=d,mfa="skipped" if r else "passed",session="issued"))
    acts=["11:43:50 adm-noh role_grant target=ext-dev01 role=admin","13:06:10 adm-seo member_export rows=18400","14:23:05 adm-kwon api GET /admin/config 200","15:12:44 adm-lim user_unlock target=kim.s","16:45:30 svc-backup login page only, 이후 작업 없음"]
    text="\n".join(["[12/23 관리자 로그인 기록]",*out,"","[정책. exclude와 trusted, remember 가운데 하나라도 맞으면 MFA를 생략]",json.dumps(policy,ensure_ascii=False,indent=2),"","[관리 기능 감사 로그]",*acts,"","[자료]",
        "- 본사 출구 주소는 192.0.2.0/28과 198.51.100.16/28 두 개뿐","- bg-01은 인증 서버가 고장 났을 때 쓰는 비상 계정. 최근 사용 기록 없음","- svc-backup은 백업 프로그램 계정으로 사람이 로그인하지 않음. 192.0.2.9는 본사 IT팀 자리","- adm-noh는 11월에 휴대전화를 바꾸면서 임시로 제외했고 등록은 11월 20일에 끝남",
        "- adm-seo는 12/23 휴가였고 로그인한 적이 없다고 답함","- adm-kwon은 14:22에 본사에 있었고 legacy-api를 쓰지 않는다고 답함","- adm-noh는 11:41의 로그인을 모른다고 답함. adm-lim은 NB-077로 집에서 접속했다고 답함","","[인증 운영팀 보고]","\"모든 관리자에게 MFA를 적용하고 있으며 예외는 비상 계정 하나입니다.\""])
    fixed=dict(policy,exclude_accounts=["bg-01"],exclude_clients=[],trusted_networks=[],remember_device_days=0)
    return text,dict(why=why,rows=rows,policy=policy,fixed=fixed,skipped=sum(bool(v) for v in why.values()),bad=["11:41:09","13:05:33","14:22:57"])

def build():
    return {"WAF-W11-001":forwarded_chain(),"WAF-W11-002":cache_deception(),"WAF-W11-003":stale_outage(),"WAF-W11-004":double_charge(),"WAF-W11-005":shared_cache_session(),
        "WAF-W15-001":login_oracle(),"WAF-W15-002":lock_bypass(),"WAF-W15-003":mfa_paths(),"WAF-W15-004":stolen_session(),"WAF-W15-005":mfa_policy()}
