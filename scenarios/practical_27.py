"""Twenty-seventh practical batch: applied versions of basic WAF items W16-W27."""
import base64, hashlib, hmac, json, posixpath, sqlite3
T="\n".join
KEY=b"demo-key-for-tests-only"
b64=lambda b:base64.urlsafe_b64encode(b).rstrip(b"=").decode()
def token(payload,alg="HS256",key=KEY):
    head=b64(json.dumps({"alg":alg,"typ":"JWT"},separators=(",",":")).encode())+"."+b64(json.dumps(payload,separators=(",",":")).encode())
    return head+"."+b64(hmac.new(key,head.encode(),hashlib.sha256).digest())
NOW=1798099200
PAYLOADS=[{"sub":"u77","role":"user","phone":"010-0000-0077","iss":"auth.example","aud":"shop","exp":NOW+600},{"sub":"u12","role":"admin","iss":"auth.example","aud":"shop","exp":NOW-86400},{"sub":"u77","role":"admin","iss":"auth.example","aud":"blog","exp":NOW+600}]

def cookie():
    return T(["[https://shop.example/login의 응답]","Set-Cookie: SID=a81f...; Path=/; Secure; HttpOnly; SameSite=Lax","","[그 뒤에 일어난 여섯 가지. 브라우저는 같음]","r1  https://shop.example/cart를 엶","r2  http://shop.example/cart를 엶(HTTPS로 바꿔 주지 않는다고 가정)","r3  https://img.shop.example/a.png를 부름","r4  other.example의 링크를 눌러 https://shop.example/cart로 이동","r5  other.example의 숨은 폼이 https://shop.example/pay로 POST를 보냄","r6  shop.example의 화면에 삽입된 스크립트가 document.cookie를 읽고, fetch(\"/pay\", {method:\"POST\"})를 실행","","[개발자 의견]","\"HttpOnly를 켰으니 XSS는 걱정 없습니다. 만료 시각을 안 적었으니 쿠키는 영원히 남습니다.\""]),{}
def jwt():
    shown=b64(json.dumps(PAYLOADS[0],separators=(",",":")).encode())
    return T(["[쇼핑몰 서버의 토큰 확인 코드]","def check(token):","    head, body, sig = token.split(\".\")","    good = b64url(hmac_sha256(KEY, head + \".\" + body))","    return json.loads(b64url_decode(body)) if hmac.compare_digest(sig, good) else None","","[오늘 들어온 토큰. 지금 시각은 "+str(NOW)+"]","t1 가운데 부분  "+shown,*[f"t{i} 푼 내용      "+json.dumps(p,ensure_ascii=False) for i,p in enumerate(PAYLOADS[1:],2)],"t4  t1에서 role만 admin으로 바꾸고 서명은 그대로 둔 것","t5  t1과 완전히 같음. 회원이 쓰는 곳이 아닌 203.0.113.77에서 옴","t1, t2, t3의 서명은 모두 맞음. aud는 이 토큰을 쓸 서비스의 이름","","[개발자 의견]","\"서명을 확인하니 다섯 개 모두 안전합니다. 내용은 암호화돼 있어 전화번호를 넣어도 됩니다.\""]),dict(tokens=[token(p) for p in PAYLOADS],in_answer=["010-0000-0077"])
def oauth():
    return T(["[일정 정리 앱 PlanX가 직원에게 안내한 두 가지 연결 방법]","A  \"회사 메일의 아이디와 비밀번호를 PlanX에 입력하세요\"","B  회사 로그인 화면으로 이동해 허용. 화면에 표시된 권한: calendar.read, mail.read, mail.send","","[B를 고른 직원의 토큰으로 온 요청]","10:01  GET /calendar/events   200   토큰의 scope: calendar.read","10:02  GET /mail/messages     200   토큰의 scope: calendar.read","","[자료]","PlanX는 일정만 정리하는 앱이라고 소개됨. 두 번째 요청의 메일 서버는 토큰이 유효한지만 확인함","","[담당자 의견]","\"B는 앱에 비밀번호가 전달되니 A와 같습니다. 직원이 허용한 것이니 요청한 권한은 문제가 없고, 토큰이 유효하니 10:02도 정상입니다.\""]),{}
def errors():
    return T(["[쇼핑몰의 오류 응답 세 가지]","e1  GET /item?id=abc   500","    \"psycopg2.errors.InvalidTextRepresentation ... SELECT * FROM items WHERE id = 'abc'","     File /srv/shop/app/db.py, line 88 ... PostgreSQL 14.2\"","e2  POST /login   없는 계정이면 \"가입되지 않은 이메일입니다\"(20ms)","                  비밀번호가 틀리면 \"비밀번호가 틀렸습니다\"(310ms)","e3  GET /order/list   502. 본문은 \"502 Bad Gateway\"","    같은 시각 앱 서버의 로그에는 이 요청이 없음. 앱은 배포로 재시작하는 중","","[관제원 의견]","\"e1은 500이니 SQL 인젝션이 성공했습니다. e3의 502도 공격으로 서버가 죽은 것입니다. e2는 친절한 안내라 문제없습니다.\""]),{}
def tls():
    return T(["[구조]","브라우저 ──HTTPS──▶ WAF(TLS를 여기서 풂) ──HTTP──▶ 앱 서버(다른 건물, 사내 전용선)","","[WAF의 접근 로그]","POST /login 200  본문: id=mina&pw=Spring2026!","","[두 제안]","가 \"개인정보가 WAF에 보이니, WAF에서 풀지 말고 암호화된 채로 앱 서버까지 그대로 넘깁시다. 탐지는 WAF가 계속하면 됩니다.\"","나 \"주소창에 자물쇠가 있으니 앱 서버까지 암호화돼 있습니다. 바꿀 것이 없습니다.\""]),{}
def sqli():
    con=sqlite3.connect(":memory:"); con.executescript("CREATE TABLE posts(id INTEGER,title TEXT,open INTEGER);INSERT INTO posts VALUES(1,'공지',1),(2,'인사 발령 초안',0),(3,'점심',1);")
    a=con.execute("SELECT id FROM posts WHERE open=1 AND title LIKE ?",("%UNION SELECT 사용법%",)).fetchall()
    b=con.execute("SELECT id, title FROM posts WHERE open=1 AND id="+"9 OR 1=1").fetchall()
    return T(["[같은 게시판의 두 기능]","A  검색   db.execute(\"SELECT id, title FROM posts WHERE open=1 AND title LIKE ?\", [\"%\" + q + \"%\"])","B  보기   db.execute(\"SELECT id, title FROM posts WHERE open=1 AND id=\" + id)","","[posts 표]","id 1 공지(open=1)   id 2 인사 발령 초안(open=0)   id 3 점심(open=1)","","[WAF와 앱의 기록 12/24]","s1  GET /search?q=UNION+SELECT+사용법   WAF \"SQL 인젝션\" 경보   앱: 결과 0건","s2  GET /view?id=9+OR+1%3D1            WAF 경보 없음          앱: 글 "+str(len(b))+"건을 돌려줌","","[관제원 의견]","\"s1은 SQL 단어가 있고 경보가 났으니 인젝션이 성공했습니다. s2는 경보가 없으니 정상입니다.\""]),dict(a=len(a),b=b,in_answer=[f"{len(b)}건"])
def command():
    return T(["[사내 도구의 네 기능. host와 expr은 사용자가 입력함]","c1  os.system(\"ping -c 1 \" + host)","c2  eval(expr)                                  # 계산기","c3  subprocess.run([\"ping\", \"-c\", \"1\", host])","c4  subprocess.run([\"sort\", name])             # 사용자가 고른 목록 파일을 정렬. name도 입력값","","[점검자가 넣은 값]","c1  host = 127.0.0.1; id","c2  expr = __import__(\"os\").getcwd()","c3  host = 127.0.0.1; id","c4  name = -o/srv/app/menu.txt","","[점검 결과 보고]","\"네 입력에 모두 명령어가 들어 있으므로 네 기능이 전부 명령 인젝션이다. 고치는 방법도 같다. 세미콜론을 지우면 된다.\""]),{}
def xss():
    return T(["[고객센터에 접수된 세 건. 모두 화면에서 스크립트가 실행됨]","x1  주소 https://shop.example/find?q=<script>...</script>를 누른 고객. 응답 HTML에 q의 값이 그대로 들어 있음","x2  12/20에 등록된 상품 후기의 본문에 스크립트가 있음. 12/24에 후기를 본 고객 여러 명의 화면에서 실행됨","x3  주소 https://shop.example/help#tab=<img src=x onerror=...>를 누른 고객. 응답 HTML에는 이 값이 없음","    화면의 스크립트: document.getElementById(\"t\").innerHTML = decodeURIComponent(location.hash.slice(5))","","[12/24의 WAF 로그]","x1  /find?q=%3Cscript%3E... 기록 있음(탐지만)","x2  후기를 보는 GET /review/880만 있고 이상한 값 없음","x3  GET /help만 있음","","[담당자 의견]","\"WAF 로그에 공격이 있는 x1만 진짜입니다. x2와 x3은 고객 PC의 악성코드 문제입니다. WAF를 차단으로 바꾸면 셋 다 막힙니다.\""]),{}
def csrf():
    return T(["[shop.example의 네 기능. 로그인 쿠키는 SID]","    요청                         로그인 확인                       그 밖의 검사","f1  POST /address/change         쿠키 SID(SameSite=None)           없음","f2  GET  /newsletter/off?go=1    쿠키 SID(SameSite=Lax)            없음. 바로 수신을 해지함","f3  POST /api/address            Authorization 헤더의 토큰(스크립트가 붙임)  없음","f4  POST /pay                    쿠키 SID(SameSite=Lax)            폼마다 다른 토큰을 서버가 확인","","[가정]","회원이 로그인한 채로 공격자의 사이트 evil.invalid를 열거나 그곳의 링크를 누름. shop.example에는 XSS가 없음","","[개발자 의견]","\"CSRF는 공격자가 우리 쿠키를 읽어 가는 공격이니 HttpOnly면 네 기능 모두 막힙니다.\""]),{}
def strip_once(name):
    return posixpath.normpath(posixpath.join("/srv/docs",name.replace("../","")))
def traversal():
    cases=["guide.pdf","../../etc/passwd","....//....//etc/passwd"]
    return T(["[문서 내려받기 코드]","def path_of(name):","    name = name.replace(\"../\", \"\")","    return os.path.normpath(os.path.join(\"/srv/docs\", name))","","[오늘 들어온 name 값과 응답]","n1  guide.pdf                 200  1.2MB","n2  ../../etc/passwd          404","n3  ....//....//etc/passwd    200  2.4KB","n4  /etc/hostname             200  9바이트","","[개발자 의견]","\"../를 지우므로 안전합니다. n2가 404인 것이 증거입니다. n3과 n4에는 ../가 없으니 정상 문서입니다.\""]),dict(paths=[strip_once(c) for c in cases+["/etc/hostname"]],in_answer=["/srv/docs/etc/passwd"])

def build():
    return {"WAF-W16-001":cookie(),"WAF-W17-001":jwt(),"WAF-W17-002":oauth(),"WAF-W21-001":errors(),"WAF-W22-001":tls(),"WAF-W23-001":sqli(),"WAF-W24-001":command(),"WAF-W25-001":xss(),"WAF-W26-001":csrf(),"WAF-W27-001":traversal()}
