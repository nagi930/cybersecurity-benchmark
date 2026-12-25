"""Third practical batch: request handling (W12) and databases (W13).
Results come from runs of Flask 3.1, Pydantic 2, Go encoding/json and PostgreSQL 16; the replay is in tests/test_practical_03.py where the tool is available."""
import json
from .base import World, after, at

HM="%H:%M:%S"
J=lambda **k:json.dumps(k,ensure_ascii=False)

MIDDLEWARE='''@app.before_request
def require_login():
    if request.method in ("OPTIONS", "HEAD"):
        return
    if request.path.endswith((".css", ".js", ".png")):
        return
    if request.path == "/login" or request.path.startswith("/public"):
        return
    if request.headers.get("X-User") is None:
        abort(401)

@app.get("/api/members/<int:mid>")
def member(mid): ...            # 없는 번호면 KeyError

@app.get("/api/reports/<path:name>")
def report(name): ...           # 마지막 점 앞까지를 보고서 이름으로 사용

@app.get("/api/cache/flush")
def flush(): ...                # 상품 캐시 전체를 비움

@app.get("/public/notice")
def notice(): ...

@app.get("/public-stats")
def stats(): ...                # 회원 수와 매출 합계'''

def auth_gaps():
    w=World(12001); t0=at("2026-12-23 02:14:00"); bad="203.0.113.35"
    rows=[(3,bad,"GET","/api/members/1","-",401,317,317),(6,bad,"GET","/api/Members/1","-",401,317,317),(9,bad,"GET","/api/members/1/","-",401,317,317),(12,bad,"GET","//api/members/1","-",401,317,317),(15,bad,"POST","/api/members/1","-",401,317,317),
      (19,bad,"OPTIONS","/api/members/1","-",200,0,0),(23,bad,"HEAD","/api/members/1","-",200,39,0),(26,bad,"HEAD","/api/members/2","-",200,39,0),(29,bad,"HEAD","/api/members/3","-",500,265,0),(35,bad,"GET","/api/members/1.css","-",404,207,207),
      (39,bad,"GET","/api/reports/2026-11","-",401,317,317),(44,bad,"GET","/api/reports/2026-11.css","-",200,1240,1240),(52,bad,"GET","/public/../api/members/1","-",404,207,207),(58,bad,"GET","/public-stats","-",200,36,36),(66,bad,"GET","/api/cache/flush","-",401,317,317),(70,bad,"HEAD","/api/cache/flush","-",200,17,0),
      (8,"10.8.1.21","GET","/api/members/2","ops-kim",200,39,39),(33,"10.8.1.21","GET","/api/reports/2026-11","ops-kim",200,1240,1240),(48,"192.0.2.44","GET","/public/notice","-",200,6,6),(61,"198.51.100.8","GET","/public/notice","-",200,6,6)]
    for s,ip,m,p,u,st,cl,sent in rows:
        t=after(t0,s); w.add(t,f'{t.strftime(HM)} {ip} {m} {p} user={u} status={st} content_length={cl} body_sent={sent}')
    text="\n".join(["[접근 로그 12/23 02:14. content_length=응답 헤더 값, body_sent=실제로 보낸 본문 크기]",*w.lines(),"","[상품 캐시 서버 로그]","02:14:58 keys=5120 hit_rate=97%","02:15:10 flushall by app-1","02:15:12 keys=3 hit_rate=2%, DB CPU 88%","","[app.py]",MIDDLEWARE,"",
        "[구성]","- 사내 게이트웨이가 로그인한 사용자의 요청에만 X-User를 넣고, 외부에서 온 X-User는 지움","- 정책: 로그인 없이 쓸 수 있는 것은 /login과 /public/notice뿐","","[개발팀 의견]","\"인증 미들웨어가 모든 요청에 걸려 있고, 위 로그에서도 회원 조회는 401로 막혔습니다.\""])
    return text,dict(attacker=bad,rows=rows)

ORDER_MODEL='''class OrderIn(BaseModel):
    item_id: int
    quantity: int
    unit_price: int | None = None
    discount: float = 0

def create_order(raw):
    o = OrderIn(**json.loads(raw))              # 실패하면 422
    price = o.unit_price or PRICE[o.item_id]
    amount = price * o.quantity * (1 - o.discount)
    save_order(o, amount)                       # amount 열은 numeric
    return 200'''
PRICE={77:12900,81:45000}
ORDERS=[("a1","192.0.2.10","ShopWeb",'{"item_id":77,"quantity":2}',200,25800),("a2","192.0.2.44","ShopApp/3.2",'{"item_id":77,"quantity":"3"}',200,38700),("a3","203.0.113.61","curl",'{"item_id":77,"quantity":"abc"}',422,None),("a4","203.0.113.61","curl",'{"item_id":77,"quantity":2.5}',422,None),
  ("a5","203.0.113.61","curl",'{"item_id":81,"quantity":1,"unit_price":0}',200,45000),("a6","203.0.113.61","curl",'{"item_id":81,"quantity":1,"unit_price":100}',200,100),("a7","198.51.100.8","ShopWeb",'{"item_id":81,"quantity":1,"memo":"문 앞"}',200,45000),("a8","203.0.113.61","curl",'{"item_id":81,"quantity":2,"discount":0.99}',200,900),
  ("a9","203.0.113.61","curl",'{"item_id":77,"quantity":-3}',200,-38700),("a10","203.0.113.61","curl",'{"item_id":81,"quantity":1,"discount":NaN}',200,"NaN"),("a11","198.51.100.31","ShopWeb",'{"item_id":81}',422,None),("a12","203.0.113.90","curl",'{"item_id":77,"quantity":1,"discount":"0.5"}',200,6450),("a13","192.0.2.71","ShopApp/4.0",'{"item_id":77,"quantity":1}',200,12900)]

def order_binding():
    w=World(12002); t=at("2026-12-22 15:00:02"); under=0
    for rid,ip,ua,raw,st,amt in ORDERS:
        t=after(t,w.r.randint(4,21)); w.add(t,f'{t.strftime(HM)} rid={rid} {ip} {ua} POST /orders {raw} -> {st}'+("" if amt is None else f' saved amount={amt}'))
        if rid in("a6","a8","a12"): d=json.loads(raw); under+=PRICE[d["item_id"]]*d["quantity"]-amt
    text="\n".join(["[주문 API 로그 12/22 15:00. 요청 본문과 저장된 금액]",*w.lines(),"","[orders.py, Pydantic 2]",ORDER_MODEL,"","[자료]","- 판매가: 77번 12,900원, 81번 45,000원. 12/22에는 할인 행사가 없고, 할인은 쿠폰 번호로 서버가 계산해야 함","- amount가 음수면 정산 프로그램이 그 금액만큼 적립금을 지급","- 구버전 앱(ShopApp/3.2)은 수량을 문자열로 보냄. 이용자의 18%가 사용 중","- memo는 웹 화면에 있는 배송 요청 칸이며 지금은 저장되지 않음","- 같은 날 마감 보고서의 매출 합계가 NaN으로 나옴","",
        "[개발팀 의견]","\"잘못된 형식은 422로 막고 있으니 입력 검증은 충분합니다. 숫자만 받도록 strict 모드만 켜면 됩니다.\""])
    return text,dict(under=under,refund=38700,rids=["a6","a8","a12"])

GATEWAY='''type Transfer struct {
    To     string `json:"to"`
    Amount int64  `json:"amount"`
}

func handle(w http.ResponseWriter, r *http.Request) {
    body, _ := io.ReadAll(r.Body)
    var t Transfer
    if err := json.Unmarshal(body, &t); err != nil { http.Error(w, "bad json", 400); return }
    if watchlist[t.To] { http.Error(w, "blocked", 403); return }
    if t.Amount > 1_000_000 { queueForApproval(t); w.WriteHeader(202); return }
    forward(w, body)              // 받은 본문을 그대로 앱에 전달
}'''
APP='''@app.post("/transfer")
def transfer():
    d = json.loads(request.data)
    ledger.move(src=g.account, to=d["to"], amount=int(d["amount"]))
    return jsonify(ok=True)'''
# body, what Go encoding/json decodes (to, amount) or an error, status, what Python json.loads yields
TRANSFERS=[('{"to":"A-100","amount":50000}',"A-100",50000,200,("A-100",50000)),('{"to":"A-100","amount":2000000}',"A-100",2000000,202,None),('{"to":"C-300","amount":1000,"Amount":4800000}',"C-300",4800000,202,None),('{"to":"C-300","amount":4800000,"Amount":1000}',"C-300",1000,200,("C-300",4800000)),
  ('{"to":"B-777","amount":30000}',"B-777",30000,403,None),('{"to":"A-100","to":"B-777","amount":30000}',"B-777",30000,403,None),('{"to":"B-777","TO":"A-100","amount":30000}',"A-100",30000,200,("B-777",30000)),('{"to":"A-100","amount":"90000"}',None,None,400,None),('{"to":"A-100","amount":7e4}',None,None,400,None),
  ('{"to":"A-100","amount":null}',"A-100",0,500,"TypeError"),('{"to":"A-100","amount":30000,"memo":"rent"}',"A-100",30000,200,("A-100",30000)),('{"to":"D-204","amount":-50000}',"D-204",-50000,200,("D-204",-50000))]

def parser_gap():
    g=World(12003); a=World(7); t=at("2026-12-22 11:20:05"); src={0:"P-010",1:"P-010",10:"P-022"}; bodies=[]
    for i,(raw,to,amt,st,app) in enumerate(TRANSFERS):
        t=after(t,g.r.randint(6,24)); rid=f"x{i+1:02}"; acct=src.get(i,"P-555")
        g.add(t,f'{t.strftime(HM)} rid={rid} account={acct} '+(f'to={to} amount={amt}' if to else 'decode error')+f' -> {st}'); bodies.append(f"{rid} {raw}")
        if app=="TypeError": a.add(t,f'{t.strftime(HM)} rid={rid} TypeError: int() argument must be ... not NoneType -> 500')
        elif app: a.add(t,f'{t.strftime(HM)} rid={rid} move src={acct} to={app[0]} amount={app[1]} committed')
    text="\n".join(["[게이트웨이 로그(Go) 12/22 11:20. 게이트웨이가 읽은 값과 최종 응답]",*g.lines(),"","[앱 로그(Python)]",*a.lines(),"","[보관된 요청 본문]",*bodies,"","[gateway.go]",GATEWAY,"","[transfer.py]",APP,"","[정책]","- 100만 원 초과 이체는 2차 승인","- B-777은 사기 신고 계좌라 이체 금지","- 고객 이체는 양수만 허용. ledger.move에는 별도 검사가 없음","",
        "[개발자 제안]","\"DisallowUnknownFields를 켜면 모르는 필드가 거부되니 해결됩니다.\""])
    return text,dict(rows=TRANSFERS,over=4800000,watch=30000,negative=50000,account="P-555")

def open_reports():
    w=World(12004); bad="203.0.113.72"; bot="198.51.100.200"; meta={881:("11월 매출 요약","사내"),883:("파트너 단가 검토","대외비"),884:("서비스 안내 자료","공개"),886:("조직 개편안","대외비"),889:("장애 사후 보고","사내"),890:("신입 교육 일정","사내")}; anon={}
    def log(ts,ip,ua,user,path,st,size):
        t=at(ts); w.add(t,f'{t.strftime("%m-%d %H:%M:%S")} {ip} ua={ua} user={user} GET {path} {st} {size}')
        if user=="-" and st==200 and path.startswith("/reports/v2/"): anon.setdefault(int(path.rsplit("/",1)[1]),[]).append(ip)
    log("2026-12-19 10:12:40",bad,"python-requests","-","/api/reports/881",401,64); log("2026-12-20 09:40:11","192.0.2.21","Chrome","lee.k","/api/reports/881",200,20114)
    log("2026-12-20 18:22:05","192.0.2.21","Chrome","lee.k","/reports/v2/881",200,20391); log("2026-12-21 03:15:09",bot,"ExampleBot/2.1","-","/reports/v2/884",200,8802); log("2026-12-21 03:15:31",bot,"ExampleBot/2.1","-","/reports/v2/883",200,31877); log("2026-12-21 03:16:02",bot,"ExampleBot/2.1","-","/api/reports/883",401,64)
    for i,n in enumerate(range(880,892)):
        size={881:20391,883:31877,884:8802,886:44120,889:15230}.get(n); log(f"2026-12-22 22:41:{4+i*3:02}",bad,"python-requests","-",f"/reports/v2/{n}",200 if size else 404 if n!=890 else 429,size or 58)
    log("2026-12-22 23:05:12","192.0.2.21","Chrome","park.s","/reports/v2/890",200,9120); log("2026-12-22 08:00:01","10.8.0.3","kube-probe","-","/healthz",200,2); log("2026-12-22 14:20:44","198.51.100.61","Chrome","-","/share/k3J9-7TqL",200,12007); log("2026-12-23 09:02:17","192.0.2.44","Chrome","-","/reports/v2/886",200,44120)
    code='''api = Blueprint("api", __name__, url_prefix="/api")
api.before_request(require_login)
app.register_blueprint(api)
app.register_blueprint(health)                      # /healthz
app.register_blueprint(share, url_prefix="/share")  # 추측할 수 없는 토큰으로 여는 외부 공유
# 12/20 18:00 배포
app.register_blueprint(reports_v2, url_prefix="/reports/v2")'''
    text="\n".join(["[접근 로그 12/19~12/23 가운데 보고서와 비로그인 요청]",*w.lines(),"","[main.py]",code,"","[보고서 등급]",*[f"- {k} {a}: {b}" for k,(a,b) in meta.items()],"","[자료]","- 192.0.2.44는 본사 회의실의 공용 주소","- 사내와 대외비는 로그인한 직원만 열 수 있음. 공개는 누구나 열 수 있음","- ExampleBot은 외부 검색 서비스의 수집기","","[개발팀 의견]","\"보고서 번호를 아는 직원만 주소를 열 수 있고, 외부에서 본 흔적은 12월 22일 한 번뿐입니다.\""])
    leaked={k:sorted(set(v)) for k,v in anon.items() if meta[k][1]!="공개"}
    return text,dict(leaked=leaked,secret=[k for k in leaked if meta[k][1]=="대외비"],bot=[k for k,v in leaked.items() if bot in v],first="12-21 03:15:31")

def second_order():
    code='''def a_find(nick):
    return db.execute("select id from members where nick = %s", [nick])

def b_show(mid):
    return db.execute(f"select nick from members where id = {int(mid)}")

def c_rename(mid, nick):
    db.execute("update members set nick = %s where id = %s", [nick, mid])

def d_reward(winners):                     # 매일 03:00 이벤트 당첨자 적립
    for mid in winners:
        nick = db.execute("select nick from members where id = %s", [mid]).fetchone()[0]
        db.execute(f"update members set points = points + 500 where nick = '{nick}'")

def e_search(q):
    return db.execute("select * from find_posts(%s)", [q])'''
    fn="""create function find_posts(q text) returns setof posts language plpgsql as $$
begin
  return query execute 'select * from posts where not secret and title like ''%' || q || '%''';
end $$;"""
    log=['12-22 22:41:07 app update members set nick = $1 where id = $2  args=["z\' or \'1\'=\'1", 1207]  UPDATE 1','12-22 22:41:19 app select id from members where nick = $1  args=["z\' or \'1\'=\'1"]  SELECT 1','12-22 22:43:52 app select nick from members where id = 1207  SELECT 1',
      '12-22 22:44:30 app select * from find_posts($1)  args=["배송"]  SELECT 3','12-22 22:45:02 app select * from find_posts($1)  args=["zz%\' or true --"]  SELECT 100','12-22 22:51:44 app select * from find_posts($1)  args=["환불"]  SELECT 5',
      '12-23 03:00:00 batch select nick from members where id = $1  args=[3]  SELECT 1',"12-23 03:00:00 batch update members set points = points + 500 where nick = 'user3'  UPDATE 1",'12-23 03:00:00 batch select nick from members where id = $1  args=[1207]  SELECT 1',"12-23 03:00:00 batch update members set points = points + 500 where nick = 'z' or '1'='1'  UPDATE 2400",
      '12-23 03:00:01 batch select nick from members where id = $1  args=[55]  SELECT 1',"12-23 03:00:01 batch update members set points = points + 500 where nick = 'user55'  UPDATE 1"]
    text="\n".join(["[repo.py. db.execute의 두 번째 인자는 드라이버가 바인딩]",code,"","[DB 함수]",fn,"","[DB 감사 로그. 마지막은 처리한 행 수]",*log,"","[자료]","- members는 2,400명, posts는 100건이고 이 가운데 20건은 secret=true(회원에게 보이지 않는 글)","- 12/23 당첨자는 3, 1207, 55번","- nick은 중복될 수 없음","",
        "[코드 점검 결과(자동 도구)]","- b_show: SQL 문자열 조립 발견, 위험 높음","- 나머지: 바인딩 사용, 문제 없음"])
    return text,dict(rows=2400,over=2400*500-500,secret=20)

def like_and_sort():
    code='''SORT = {"new": "id desc", "hits": "hits desc"}

def search(q, sort="new", size="20"):
    order = SORT.get(sort, sort)
    sql = f"select id, title from notice where visible and title like %s order by {order} limit {int(size)}"
    return db.execute(sql, ["%" + q + "%"]).fetchall()'''
    tests=[("T1","공지","new","20건, 첫 글 40"),("T2","공지","abc",'오류: column "abc" does not exist'),("T3","공지","'abc'","오류: non-integer constant in ORDER BY"),("T4","'","new","0건"),("T5","공지","1","20건, 첫 글 1"),("T6","공지","(select 1)","20건, 첫 글 1"),
      ("T7","공지","case when (select count(*) from members)>2000 then id else -id end","20건, 첫 글 1"),("T8","공지","case when (select count(*) from members)>9000 then id else -id end","20건, 첫 글 40"),("T9","%","new","20건, 첫 글 42"),("T10","_","new","20건, 첫 글 42"),("T11","100%","new","1건, 글 41")]
    text="\n".join(["[search.py]",code,"","[개발팀의 보안 시험 결과. sort와 q는 주소의 값을 그대로 넣음]",*[f"{i}  q={q}  sort={s}  -> {r}" for i,q,s,r in tests],"","[자료]","- notice에는 보이는 글 41건: 1번부터 40번까지 가운데 13번을 뺀 39건은 제목이 '공지 N', 41번은 '할인율 100% 이벤트', 42번은 '서버_점검'","- DB 계정은 members 테이블도 읽을 수 있음","- 회원 수는 공개하지 않는 정보","",
        "[개발팀 결론]","\"따옴표를 넣어도(T4) 오류가 없고, 이상한 정렬 값은 DB가 거부하므로(T2, T3) SQL 인젝션은 없습니다.\""])
    return text,dict(low=2000,high=9000)

# (session, statement, server response) captured from PostgreSQL 16 with a role that lacks DELETE on ledger
PGTX=[("t1","BEGIN","BEGIN"),("t1","UPDATE acct SET bal=bal-20000 WHERE id='A'","UPDATE 1"),("t1","UPDATE acct SET bal=bal+20000 WHERE id='B'","UPDATE 1"),("t1","INSERT INTO ledger VALUES(nextval('slip'),'A->B 20000')","INSERT 0 1"),("t1","ROLLBACK","ROLLBACK"),
 ("t2","BEGIN","BEGIN"),("t2","UPDATE acct SET bal=bal-10000 WHERE id='B'","UPDATE 1"),("t2","SAVEPOINT s1","SAVEPOINT"),("t2","UPDATE acct SET bal=bal+10000 WHERE id='D'","UPDATE 1"),("t2","ROLLBACK TO s1","ROLLBACK"),("t2","UPDATE acct SET bal=bal+10000 WHERE id='C'","UPDATE 1"),("t2","INSERT INTO ledger VALUES(nextval('slip'),'B->C 10000')","INSERT 0 1"),("t2","COMMIT","COMMIT"),
 ("t3","BEGIN","BEGIN"),("t3","UPDATE acct SET bal=bal-30000 WHERE id='A'","UPDATE 1"),("t3","DELETE FROM ledger WHERE n=502","ERROR: permission denied for table ledger"),("t3","UPDATE acct SET bal=bal+30000 WHERE id='D'","ERROR: current transaction is aborted, commands ignored until end of transaction block"),("t3","COMMIT","ROLLBACK"),
 ("-","UPDATE acct SET bal=bal-5000 WHERE id='A'","UPDATE 1"),("-","UPDATE acct SET bal=bal+5000 WHERE id='E'","UPDATE 0"),
 ("t4","BEGIN","BEGIN"),("t4","UPDATE acct SET bal=bal-15000 WHERE id='A'","UPDATE 1"),("t4","UPDATE acct SET bal=bal+15000 WHERE id='D'","UPDATE 1"),("t4","INSERT INTO ledger VALUES(nextval('slip'),'A->D 15000')","INSERT 0 1"),("t4","COMMIT","COMMIT")]

def tx_audit():
    w=World(13003); t=at("2026-12-22 13:00:01"); app=World(8); last=None
    note={"t1":"req=p1 A->B 20,000원: 문자 발송 \"20,000원이 입금되었습니다\", 이후 한도 초과로 rollback()","t2":"req=p2 B->C 10,000원: commit() 반환, 이체 완료 표시","t3":"req=p3 A->D 30,000원: 문장 오류를 경고로만 기록하고 계속, commit() 반환, 이체 완료 표시","-":"req=p4 A->E 5,000원: 재시도 경로(autocommit), 오류 없음, 이체 완료 표시","t4":"req=p5 A->D 15,000원: commit() 반환, 이체 완료 표시"}
    for i,(s,q,r) in enumerate(PGTX):
        t=after(t,w.r.randint(0,1) if s==last else w.r.randint(9,30)); last=s; w.add(t,f'{t.strftime(HM)} [{s}] {q}  => {r}')
        if i+1==len(PGTX) or PGTX[i+1][0]!=s: app.add(t,f'{t.strftime(HM)} {note[s]}')
    text="\n".join(["[DB 로그(PostgreSQL 16) 12/22. 대괄호는 트랜잭션, -는 트랜잭션 없이 실행. =>는 서버의 응답]",*w.lines(),"","[앱 로그]",*app.lines(),"","[자료]","- 13:00 잔액: A 100,000 / B 50,000 / C 30,000 / D 0. 계좌 E는 없음","- slip은 전표 번호를 만드는 시퀀스이며 다음 값은 501이었음","- 앱의 DB 계정은 ledger에 INSERT와 SELECT만 가능","- 다른 접속의 변경은 없었음. DB는 지금 점검 중이라 조회할 수 없음"])
    return text,dict(balance=dict(A=80000,B=40000,C=40000,D=15000),ledger=[502,503],lost=5000)

def error_leak():
    w=World(13005); d=World(9); t0=at("2026-12-24 01:20:00"); bad="198.51.100.166"
    ver="PostgreSQL 16.16 (Ubuntu 16.16-0ubuntu0.24.04.1) on x86_64-pc-linux-gnu, 64-bit"
    rows=[(4,"/items?name=item3",200,"items: 1"),(11,"/items?name='",500,'unterminated quoted string at or near "\'\'\'"'),(17,"/items?name=''",200,"items: 0"),(26,"/items?name=item3' and '1'='1",200,"items: 1"),(33,"/items?name=item3' and '1'='2",200,"items: 0"),
      (52,"/items?name=item3' and 1=cast(version() as int)--",500,f'invalid input syntax for type integer: "{ver}"'),(66,"/items?name=item3' and 1=cast((select current_user) as int)--",500,'invalid input syntax for type integer: "shop_app"'),
      (95,"/items?name=item3' and 1=cast((select count(*) from partner_keys) as int)--",200,"items: 1"),(118,"/items?name=item3' and 1=cast((select key from partner_keys limit 1) as int)--",500,'invalid input syntax for type integer: "SK-7731-ABQ"'),
      (131,"/stock?date=2026-01-01",200,"items: 30"),(138,"/stock?date='",500,'invalid input syntax for type date: "\'"'),(144,"/stock?date=2026-13-01",500,'date/time field value out of range: "2026-13-01"'),(150,"/stock?date=2026-01-01' or '1'='1",500,'invalid input syntax for type date: "2026-01-01\' or \'1\'=\'1"')]
    for s,p,st,body in rows:
        t=after(t0,s); w.add(t,f'{t.strftime(HM)} {bad} GET {p} -> {st} body: {body}')
        if st==500:
            q=f"select id, name from items where name = '{p.split('=',1)[1]}'" if p.startswith("/items") else "select id from items where made = $1::date"
            d.add(t,f'{t.strftime(HM)} ERROR: {body}  STATEMENT: {q}'+("  CONTEXT: portal parameter $1" if p.startswith("/stock") else ""))
    for s,p,b in ((41,"/items?name=item12","items: 1"),(88,"/stock?date=2026-01-01","items: 30"),(126,"/items?name=item7","items: 1")): t=after(t0,s); w.add(t,f'{t.strftime(HM)} 192.0.2.44 GET {p} -> 200 body: {b}')
    text="\n".join(["[접근 로그 12/24 01:20. 주소는 읽기 쉽게 디코딩했고 body는 응답의 요점]",*w.lines(),"","[DB 오류 로그]",*d.lines(),"","[자료]","- 앱은 debug 모드로 실행 중이라 DB 오류 문구가 응답에 그대로 나옴","- partner_keys는 배송사 API 키를 보관하는 테이블","- WAF: DetectionOnly, /items와 /stock의 요청 8건을 SQL 인젝션으로 탐지","","[개발팀 의견]","\"공격 문장은 모두 DB에서 오류로 거부됐으므로 실패한 공격입니다. /stock도 같은 오류가 나니 두 곳을 같이 고치겠습니다.\""])
    return text,dict(leaked=["16.16","shop_app","SK-7731-ABQ"],attacker=bad)

def build():
    return {"WAF-W12-001":auth_gaps(),"WAF-W12-002":order_binding(),"WAF-W12-003":parser_gap(),"WAF-W12-004":open_reports(),"WAF-W13-001":second_order(),"WAF-W13-002":like_and_sort(),"WAF-W13-003":tx_audit(),"WAF-W13-005":error_leak()}
