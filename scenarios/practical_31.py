"""Thirty-first practical batch: the last items whose data gave the answer away (W17, W21, W23, W29)."""
import re, sqlite3
T="\n".join
RULE=r"(?i)\bunion\s+select\b"
Q={"q201":"trade union select committee minutes","q214":"x' union select id,email from members--","q230":"law' UNION/**/SELECT id,email FROM members--"}

def db():
    con=sqlite3.connect(":memory:")
    con.executescript("CREATE TABLE docs(id INTEGER,title TEXT,cat TEXT);CREATE TABLE members(id INTEGER,email TEXT);INSERT INTO docs VALUES(1,'Trade Union Select Committee Minutes 2024','law'),(2,'trade union select committee minutes 2025','law'),(3,'Library Rules','law');")
    con.executemany("INSERT INTO members VALUES(?,?)",[(i,f"m{i}@example.invalid") for i in range(1,42)])
    return con
def bound(con,q): return con.execute("SELECT id,title FROM docs WHERE title LIKE ?",[f"%{q}%"]).fetchall()
def joined(con,q): return con.execute("SELECT id,title FROM docs WHERE cat='"+q+"'").fetchall()
def library():
    con=db(); hit={k:bool(re.search(RULE,v)) for k,v in Q.items()}
    a,b,c=len(bound(con,Q["q201"])),len(bound(con,Q["q214"])),len(joined(con,Q["q230"]))
    mark=lambda k:"일치, 기록만" if hit[k] else "일치 없음"
    return T(["[규칙 1000231]  정규식 "+RULE+"   동작: 기록만(COUNT)","","[WAF 로그 12/24. 입력값은 디코딩한 것]",f"q201  10:02  GET /library/search  q={Q['q201']}        {mark('q201')}",f"q214  10:40  GET /library/search  q={Q['q214']}   {mark('q214')}",f"q230  10:44  GET /library/list    cat={Q['q230']}   {mark('q230')}","","[앱 로그]",f"q201  사용자 librarian03   {a}행",f"q214  로그인 안 함 198.51.100.35   {b}행",f"q230  로그인 안 함 198.51.100.35   {c}행","","[코드]","search  db.execute(\"SELECT id,title FROM docs WHERE title LIKE ?\", [f\"%{q}%\"])","list    db.execute(\"SELECT id,title FROM docs WHERE cat='\" + cat + \"'\")","","[자료]  law 분류의 문서는 3건. members 표는 회원 41명의 이메일","","[보안팀 의견]","\"규칙에 걸린 두 건이 공격입니다. 규칙을 차단으로 바꾸면 해결됩니다.\""]),dict(in_answer=[f"{c}행","41명"])
def webhook():
    return T(["[웹훅 시험 기능]  관리자가 주소를 넣으면 서버가 그 주소로 시험 요청을 보내고 상태와 본문 앞 200자를 보여 줌","","[연동 등록부]  partner  hooks.partner.example.invalid  203.0.113.20  담당 ops-kim. 12/24 14:00~15:00 점검 예정","","[시험 기록 12/24. 요청한 계정은 모두 ops-kim]","h1  14:12  url=https://hooks.partner.example.invalid/in","    조회한 IP 203.0.113.20   접속한 IP 203.0.113.20   이동 없음   200 \"ok\"","h2  14:20  url=https://hooks.partner.example.invalid/in?next=1","    조회한 IP 203.0.113.20   접속한 IP 203.0.113.20 → 302 http://10.0.5.7:9200/_cat/indices → 접속한 IP 10.0.5.7   200 \"customers 1.2gb ...\"","h3  23:47  url=https://hooks.partner.example.invalid/in","    조회한 IP 203.0.113.20   접속한 IP 10.0.5.7   이동 없음   연결 실패(인증서 이름 불일치)","","[자료]","- 코드는 이름을 조회해 사내 주소가 아닌지 확인한 뒤, 접속 라이브러리에 이름을 그대로 넘김. 이동 응답은 따라감","- 10.0.5.7은 사내 검색 서버. 로그인이 없음","- ops-kim의 23:40 로그인 출발지는 203.0.113.177. 평소는 사내망","","[담당자 의견]","\"등록된 파트너 주소이고 담당자가 시험한 것이니 세 건 모두 정상입니다.\""]),{}
def debug():
    return T(["[외부 점검 보고] \"API 세 곳에서 디버그 기능이 노출됨\"","","r1  GET /v3/orders?debug=true      400","    {\"error\":\"invalid_parameter\",\"detail\":\"unknown query parameter: debug\",\"request_id\":\"77ab\"}","r2  GET /v2/orders  헤더 X-Debug: 1   200","    {\"orders\":[...],\"_debug\":{\"sql\":\"SELECT * FROM orders WHERE uid=91\",\"db\":\"db-main.internal\",\"ms\":14}}","r3  GET /health?verbose=1           200","    {\"status\":\"ok\"}","","[우리 팀이 다시 보낸 요청]","r4  GET /v3/orders?abc=1            400  detail이 \"unknown query parameter: abc\"인 것만 다름","r5  GET /v2/orders  헤더 없음          200  {\"orders\":[...]}","r6  GET /health                     200  {\"status\":\"ok\"}","","[운영 설정]","v3  DEBUG=false","v2  설정 저장소에는 DEBUG=false. 실행 중인 서버 3대 중 1대는 8월에 손으로 켠 DEBUG=true. 요청은 세 대에 번갈아 감","","[두 사람의 의견]","가 \"저장소의 설정이 모두 false이니 보고가 틀렸습니다.\"","나 \"debug라는 글자가 응답에 있으니 r1도 디버그 노출입니다.\""]),{}
NOW=1798099200
def tokens():
    n=NOW
    return T(["[주문 API의 기준]","발급자 https://id.example.invalid, 대상 orders-api, 알고리즘 RS256만, 시계 오차 60초까지 허용","GET /orders에는 scope orders.read, POST /orders에는 orders.write가 필요","","[지금 시각]  "+str(n),"","[들어온 요청과 토큰. 서명은 헤더에 적힌 알고리즘으로 확인한 결과]",f"A  GET   RS256 맞음  aud=[\"billing-api\",\"orders-api\"]  exp={n+3600}  scope=orders.read",f"B  GET   RS256 맞음  aud=\"billing-api\"                 exp={n+3600}  scope=orders.read",f"C  GET   RS256 맞음  aud=\"orders-api\"                  exp={n-30}  scope=orders.read",f"D  GET   RS256 맞음  aud=\"orders-api\"                  nbf={n+300}  exp={n+3900}  scope=orders.read",f"E  GET   HS256 맞음  aud=\"orders-api\"                  exp={n+3600}  scope=orders.read. 확인에 쓴 키는 우리가 공개한 RSA 공개키 파일의 내용",f"F  POST  RS256 맞음  aud=\"orders-api\"                  exp={n+3600}  scope=orders.read","iss는 모두 https://id.example.invalid","","[개발자 의견]","\"서명이 모두 맞으니 여섯 개를 다 받으면 됩니다. 만료된 C만 거절하겠습니다.\""]),{}

def build():
    return {"WAF-W23-002":library(),"WAF-W29-003":webhook(),"WAF-W21-003":debug(),"WAF-W17-004":tokens()}
