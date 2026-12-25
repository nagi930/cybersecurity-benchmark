"""Seventh practical batch: body formats (W06), HTML and DOM (W07), vendor WAF logs (W39).
Parser and browser results follow ModSecurity 2.9.7, Werkzeug, Python 3 and Chromium."""
import json

T="\n".join
J=lambda **k:json.dumps(k,ensure_ascii=False)

def json_order():
    return T(["[작업 자동화 서버에 보낸 JSON. 서버는 steps를 적힌 순서대로 실행하고, 나머지는 이름으로 찾아 씀]","P1  {\"user\": \"kim\", \"steps\": [\"backup\", \"delete\"]}","P2  {\"steps\": [\"backup\", \"delete\"], \"user\": \"kim\"}","P3  {\"user\": \"kim\", \"steps\": [\"delete\", \"backup\"]}","P4  {\"user\": \"kim\", \"user\": \"admin\", \"steps\": [\"backup\"]}","","[서버 로그]","P4를 앞단 검사기는 user=kim으로, 작업 서버는 user=admin으로 기록","","[담당자 의견]","\"JSON은 순서가 없으니 P1, P2, P3은 모두 같은 요청입니다.\""]),{}

def xml_identity():
    x='<Response>\n  <Assertion id="a1">\n    <NameID>admin@example.invalid<!-- -->.attacker.invalid</NameID>\n    <Role level="user">viewer</Role>\n    <Note><![CDATA[<b>5 < 7</b>]]></Note>\n  </Assertion>\n</Response>'
    return T(["[로그인 연동에 쓰는 XML. 인증 서버가 서명함]",x,"","[같은 문서를 읽은 두 프로그램의 기록]","인증 서버  NameID = admin@example.invalid.attacker.invalid  (주석을 빼고 글자를 모두 이음)","회사 앱    NameID = admin@example.invalid                    (NameID의 첫 번째 글자 조각만 읽음)","","[자료]","- attacker.invalid 도메인의 계정은 누구나 가입해 만들 수 있음","- 회사 앱은 NameID로 회원을 찾고, 권한은 자기 DB에서 읽음. 서명 검사는 통과함","","[개발자 의견]","\"level=\\\"user\\\"라고 적혀 있으니 일반 사용자이고, 주석은 화면에 보이지 않으니 영향이 없습니다.\""]),dict(app="admin@example.invalid",idp="admin@example.invalid.attacker.invalid")

def multipart():
    return T(["[프로필 저장 요청. 줄 끝의 CRLF는 생략]","POST /profile HTTP/1.1","Content-Type: multipart/form-data; boundary=XbQ7","","--XbQ7","Content-Disposition: form-data; name=\"title\"","","profile","--XbQ7","Content-Disposition: form-data; name=\"photo\"; filename=\"me.png\"","Content-Type: image/png","","<?php echo 1; ?>","--XbQ7","Content-Disposition: form-data; name=\"title\"","","admin","--XbQ7--","","[기록]","WAF  title=admin (같은 이름이 있으면 마지막 값을 검사), photo의 형식 image/png 확인됨","앱   title=profile (첫 번째 값을 사용), 사진을 me.png로 저장","","[담당자 의견]","\"파일 이름이 .png이고 Content-Type도 image/png이므로 그림 파일이 맞습니다.\""]),{}

CT=[("c1","application/json","JSON","name, q","403 차단"),("c2","text/plain","없음","없음","200"),("c3","application/x-www-form-urlencoded","폼","본문 전체가 이름 하나","200"),("c4","application/vnd.api+json","없음","없음","200"),("c5","Application/JSON; charset=utf-8","JSON","name, q","403 차단")]
def content_type():
    return T(["[다섯 요청의 본문은 모두 같음]","{\"name\":\"kim\",\"q\":\"1 union select 2\"}","","id  Content-Type                         WAF의 본문 처리기  WAF가 검사한 인자        결과",*[f"{i}  {c:<35}  {p:<4}             {a:<20}  {r}" for i,c,p,a,r in CT],"","[앱이 실행한 SQL]","c2  select * from members where memo = '1 union select 2'   (문자열 조립)","c3  실행 없음. 400 \"JSON 형식이 아님\"","c4  select * from members where memo = '1 union select 2'   (문자열 조립)","","[WAF 설정(ModSecurity)]","SecRule REQUEST_HEADERS:Content-Type \"^application/json\" \"id:20001,phase:1,pass,nolog,t:none,t:lowercase,ctl:requestBodyProcessor=JSON\"","SecRule ARGS \"@contains union select\" \"id:20002,phase:2,deny,status:403\"","","[app.py]","if request.is_json or request.mimetype == \"text/plain\":     # 예전 단말기가 text/plain으로 보냄","    data = json.loads(request.get_data())","else:","    abort(400, \"JSON 형식이 아님\")","","[자료]","- request.is_json은 application/json과 application/...+json을 참으로 봄","","[분석가 의견]","\"c2, c3, c4는 WAF가 검사해 이상이 없어서 통과시킨 것입니다.\""]),dict(unseen=["c2","c4"])

PAYLOADS=['{"tags":["blue","green"],"count":2}','{"tags":["blue"],"count":"2"}','{"tags":"blue,green","count":2}','{"tags":[],"count":2.0,"memo":null}','{"tags":["blue"],"count":2,"gift":"false"}','{"tags":["blue"],"memo":""}']
SCHEMA='{"type":"object","required":["tags","count"],"properties":{"tags":{"type":"array","items":{"type":"string"}},"count":{"type":"integer","minimum":1},"memo":{"type":["string","null"]},"gift":{"type":"boolean"}}}'
def json_types():
    return T(["[주문 옵션 API의 명세(JSON Schema)]",SCHEMA,"","[거래처가 보낸 본문]",*[f"t{i}  {p}" for i,p in enumerate(PAYLOADS,1)],"","[검증 없이 배포된 앱의 코드(Python)]","for tag in data[\"tags\"]: add_label(tag)","if data.get(\"gift\"): add_gift_wrap()          # 포장비 3,000원 추가","total = price * data[\"count\"]","","[거래처 의견]","\"t5는 선물 포장을 하지 말라고 false로 보냈는데 포장비가 청구됐습니다. t3은 두 개를 보냈는데 이상한 라벨이 열 개 붙었습니다.\""]),dict(bad=["t2","t3","t5","t6"],labels=len("blue,green"))

INPUTS=["blue","blue sky","x autofocus onfocus=run()"]
def html_attrs():
    return T(["[상품 검색 화면의 템플릿]","<label for=\"c\">색상</label>","<input id=\"c\" class=\"box wide\" value={{ color }}>","","템플릿은 {{ }} 안의 값에서 & < > \" ' 를 문자 참조로 바꿔 넣음","","[이용자가 넣은 color 값과 만들어진 HTML]",*[f"i{i}  {v:<27} <input id=\"c\" class=\"box wide\" value={v}>" for i,v in enumerate(INPUTS,1)],"","[자료]","- i2를 넣은 이용자는 검색칸에 blue만 남는다고 신고","- run()은 화면에 있는 임의의 함수","","[개발자 의견]","\"꺾쇠와 따옴표를 모두 바꾸므로 태그를 넣을 수 없습니다. 안전합니다.\""]),{}

def dom_diff():
    return T(["[서버가 보낸 HTML]","1  <ul id=\"list\"><li>one<li>two</ul>","2  <table><tr><td>A</table>","3  <p>first<div>inner</div>last","4  <script>","5  var ul = document.getElementById(\"list\");","6  ul.children[0].textContent = \"ONE\";","7  var li = document.createElement(\"li\"); li.textContent = \"three\"; ul.append(li);","8  </script>","","[개발자 도구에서 본 DOM]","ul#list","  li \"ONE\"","  li \"two\"","  li \"three\"","table","  tbody","    tr","      td \"A\"","p \"first\"","div \"inner\"","\"last\"","script","","[신입 분석가의 보고]","\"원본에 없는 tbody와 three가 있고 one이 ONE으로 바뀌었습니다. 누군가 서버의 HTML을 조작했습니다.\""]),dict(parser=["tbody"],script=["ONE","three"])

CONTEXTS=["<p>{값}</p>","<input value=\"{값}\">","<button onclick=\"show('{값}')\">보기</button>","<a href=\"{값}\">홈페이지</a>","<script>var name = '{값}';</script>"]
def contexts():
    return T(["[프로필 화면의 템플릿. {값}에는 HTML 인코딩(& < > \" ')을 한 회원의 소개 글이 들어감]",*[f"K{i}  {c}" for i,c in enumerate(CONTEXTS,1)],"","[시험한 입력. 실행되면 화면 변수 X가 1이 됨]","V1  ');window.X=1;//","V2  javascript:window.X=1","V3  <img src=x onerror=window.X=1>","","[HTML에 들어간 모양]","V1  &#x27;);window.X=1;//","V2  javascript:window.X=1","V3  &lt;img src=x onerror=window.X=1&gt;","","[개발자 의견]","\"다섯 곳 모두 HTML 인코딩을 했으므로 XSS는 없습니다.\""]),dict(ran=[("K3","V1"),("K4","V2")])

def dom_actor():
    rows=[J(t="10:02:11.120",node="span#total",old="",new="48,000원",stack="render@/static/app.js:210 < load@/static/app.js:88"),J(t="10:02:11.402",node="p#account",old="",new="가상계좌 110-***-1234",stack="render@/static/app.js:231 < load@/static/app.js:88"),J(t="10:02:12.030",node="div#coupon-popup",old="(없음)",new="<div>쿠폰 찾는 중</div>",stack="inject@chrome-extension://abcd/content.js:14"),J(t="10:02:13.855",node="p#account",old="가상계좌 110-***-1234",new="가상계좌 902-***-7788",stack="n@/static/vendor/chat.js:1 < t@/static/vendor/chat.js:1"),J(t="10:02:14.200",node="span#total",old="48,000원",new="45,000원",stack="applyCoupon@/static/app.js:305 < onclick")]
    return T(["[결제 화면의 원본 HTML 일부]","<span id=\"total\"></span> <p id=\"account\"></p>","","[DOM 변경 기록. 바뀐 요소, 이전 값, 새 값, 바꾼 코드의 호출 순서]",*rows,"","[서버 API 기록]","10:02:11.050 GET /api/order/5521 200 {\"total\":48000,\"account\":\"110-***-1234\"}","10:02:14.150 POST /api/order/5521/coupon 200 {\"total\":45000}","","[자료]","- chat.js는 상담 업체의 스크립트를 우리 서버에 복사해 둔 파일. 저장소에 등록된 해시 9f2c, 지금 서버의 파일 해시 41be","- 고객센터: 같은 날 \"안내받은 계좌로 보냈는데 입금 확인이 안 된다\"는 문의 6건","","[개발자 의견]","\"원본 HTML에는 계좌가 비어 있고 나중에 채우는 구조입니다. DOM이 바뀌는 것은 정상 기능이고, 이상하다면 이용자의 확장 프로그램 때문입니다.\""]),dict(actor="chat.js")

def aws_logs():
    a=[dict(timestamp="13:00:01",action="ALLOW",terminatingRuleId="Default_Action",httpSourceName="ALB",ruleGroupList=[],nonTerminatingMatchingRules=[dict(ruleId="SearchMonitor",action="COUNT")],httpRequest=dict(uri="/search",requestId="1-67af-01")),
       dict(timestamp="13:00:04",action="ALLOW",terminatingRuleId="Default_Action",httpSourceName="ALB",ruleGroupList=[dict(ruleGroupId="AWS#AWSManagedRulesSQLiRuleSet",nonTerminatingMatchingRules=[dict(ruleId="SQLi_QUERYARGUMENTS",action="COUNT",overriddenAction="BLOCK")])],nonTerminatingMatchingRules=[],httpRequest=dict(uri="/item",requestId="1-67af-02")),
       dict(timestamp="13:00:09",action="BLOCK",terminatingRuleId="DenyAdmin",httpSourceName="ALB",ruleGroupList=[],nonTerminatingMatchingRules=[dict(ruleId="SearchMonitor",action="COUNT")],httpRequest=dict(uri="/admin/search",requestId="1-67af-03")),
       dict(timestamp="13:00:12",action="ALLOW",terminatingRuleId="PartnerAllow",httpSourceName="ALB",ruleGroupList=[],nonTerminatingMatchingRules=[],httpRequest=dict(uri="/item",requestId="1-67af-04"))]
    return T(["[AWS WAF 로그(일부 필드). 웹 ACL은 ALB에 연결됨]",*[json.dumps(x) for x in a],"","[웹 ACL의 규칙 순서]","1 PartnerAllow  협력사 주소면 ALLOW","2 SearchMonitor  주소에 search가 있으면 COUNT","3 AWSManagedRulesSQLiRuleSet  모든 규칙을 COUNT로 재정의","4 DenyAdmin  /admin으로 시작하면 BLOCK","기본 조치 ALLOW","","[앱 로그. X-Amzn-Trace-Id의 Root 값과 결과]","1-67af-01 GET /search 200 rows=12","1-67af-02 GET /item 200 sql=\"select * from item where id = $1\" [입력 전체가 문자열 하나로 바인딩, 0건]","1-67af-04 GET /item 200 sql=\"select * from item where id = $1\" [입력 전체가 문자열 하나로 바인딩, 0건]","","[ALB 접근 로그의 1-67af-04]","GET /item?id=7 or 1=1","","[분석가 의견]","\"SQLi 규칙은 COUNT이므로 AWS가 위험하지 않다고 본 규칙입니다. 네 번째 요청은 걸린 규칙이 없으니 정상입니다.\""]),{}

def aws_types():
    a=[dict(action="BLOCK",terminatingRuleId="LoginRate",terminatingRuleType="RATE_BASED",rateBasedRuleList=[dict(limitKey="IP",maxRateAllowed=100,limitValue="192.0.2.30")],httpRequest=dict(clientIp="192.0.2.30",uri="/login",requestId="b1")),
       dict(action="BLOCK",terminatingRuleId="CommonRules",terminatingRuleType="MANAGED_RULE_GROUP",ruleGroupList=[dict(ruleGroupId="AWS#AWSManagedRulesCommonRuleSet",terminatingRule=dict(ruleId="SizeRestrictions_BODY",action="BLOCK"))],httpRequest=dict(clientIp="198.51.100.8",uri="/upload/contract",requestId="b2")),
       dict(action="BLOCK",terminatingRuleId="DenyPolicy",terminatingRuleType="REGULAR",ruleGroupList=[],httpRequest=dict(clientIp="203.0.113.77",uri="/reports/2026-11",requestId="b3"))]
    return T(["[고객센터에 접수된 차단 세 건의 AWS WAF 로그(일부 필드)]",*[json.dumps(x) for x in a],"","[웹 ACL의 규칙 순서]","1 LoginRate(속도 기반)  2 CommonRules(관리형)  3 DenyPolicy(일반)  4 SQLiRules(관리형)","","[DenyPolicy의 조건]","국가 코드가 KR이 아니고 주소가 /reports로 시작함","","[자료]","- 192.0.2.30은 직원 400명이 함께 쓰는 거래처의 공용 주소. 09:00에 업무 시작","- SizeRestrictions_BODY는 본문이 8KB를 넘는 요청을 막는 규칙. 계약서 파일은 보통 2MB","- 203.0.113.77은 해외 출장 중인 임원이 쓰는 호텔 주소","","[관제원 의견]","\"세 건 모두 BLOCK이므로 공격입니다. b3은 SQL 인젝션 규칙에는 걸리지 않았으니 SQL 인젝션은 아닙니다.\""]),{}

AZ=[("z1",[("920350","Matched"),("949110","Blocked")],"/catalog","203.0.113.9"),("z2",[("942100","Matched"),("942190","Matched"),("949110","Blocked")],"/item","203.0.113.9"),("z3",[("920350","Matched")],"/health","10.0.0.4"),("z4",[("920320","Matched"),("920350","Matched"),("949110","Blocked")],"/api/ping","198.51.100.40")]
def azure_sum():
    out=[J(TransactionId=t,ruleId=r,action=a,requestUri=u,clientIp=ip) for t,rs,u,ip in AZ for r,a in rs]
    return T(["[Azure Application Gateway WAF 방화벽 로그 12/23 14:00. Prevention 모드, CRS 3.2]",*out,"","[규칙의 심각도와 점수]","920320 User-Agent 없음: NOTICE 2점","920350 Host가 숫자 주소: WARNING 3점","942100 SQL 인젝션 탐지: CRITICAL 5점","942190 SQL 인젝션 탐지: CRITICAL 5점","949110 합계가 5점 이상이면 차단","","[자료]","- 198.51.100.40은 협력사의 상태 점검 프로그램. 도메인 대신 IP로 접속하고 User-Agent를 보내지 않음","- 14:00:00~14:00:30에 로그 수집기가 일부 기록을 버렸다는 경고가 있음. z1은 14:00:12의 거래","","[보고서 초안]","\"이벤트 9건 중 차단 3건, 차단율 33%. Matched 6건은 통과한 공격입니다.\""]),dict(tx=4,blocked=3)

DET=[("d1",13,"공격","SQL 인젝션 두 규칙과 XSS 규칙 일부"),("d2",3,"정상","Host가 숫자 주소"),("d3",5,"정상","게시판 HTML 태그(941320, content)"),("d4",8,"정상","게시판 HTML 태그(941320, content)와 특수 문자(942430)"),("d5",10,"공격","경로 탐색 두 규칙"),("d6",5,"정상","게시판 HTML 태그(941320, content)"),("d7",3,"공격","파일 이름의 특수 문자(942430)"),("d8",0,"정상","걸린 규칙 없음")]
def azure_detection():
    return T(["[Azure WAF, Detection 모드. 거래별로 규칙의 점수를 더하고 앱 로그로 정체를 확인한 표]","거래  점수  확인 결과  걸린 규칙",*[f"{t}    {s:>2}    {k}      {r}" for t,s,k,r in DET],"","[정책]","차단 임계값 5점. 941320은 5점, 942430은 3점","","[백엔드 로그]","d1  /item 200, DB 문장에 조건 없음(바인딩)","d5  /download 200, /srv/app/config.yml 전송","d7  /download 200, 정상 파일 이름과 비슷한 시험 요청, 404로 끝남","","[자료]","- content는 관리자 게시판의 편집기가 보내는 HTML이며 서버가 허용 태그만 남김","","[보안팀장 지시]","\"Detected는 WAF가 처리했다는 뜻이니 d1과 d5는 끝난 일이다. 오늘 바로 Prevention으로 바꿔라.\""]),dict(block=[t for t,s,*_ in DET if s>=5],fp=[t for t,s,k,_ in DET if s>=5 and k=="정상"],miss=[t for t,s,k,_ in DET if s<5 and k=="공격"])

CMP=dict(AWS=dict(attack=(200,150),normal=(9800,98)),Azure=dict(attack=(20,18),normal=(1980,198)))
def compare_products():
    return T(["[같은 달 두 제품의 집계. 확인 결과는 앱 로그로 판정한 요청 단위]","제품   구분  요청     최종 차단  탐지만 하고 통과",f"AWS    공격    200        150        30",f"AWS    정상  9,800         98       700","Azure  공격     20         18         2","Azure  정상  1,980        198        90","","[원본 로그의 이벤트 수]","AWS   요청당 1줄. 10,000줄","Azure 걸린 규칙마다 1줄. 2,860줄 중 action=Blocked 216줄","","[보고서 초안]","\"AWS 차단율 2.5%(248/10,000), Azure 차단율 7.6%(216/2,860). Azure가 세 배 잘 막으므로 AWS를 Azure로 바꿉니다.\"","","[자료]","- AWS는 고객용 쇼핑몰, Azure는 사내 결재 시스템 앞에 있음","- 두 곳에 들어온 공격의 종류와 양은 다름"]),dict(tpr=dict(AWS=75.0,Azure=90.0),fpr=dict(AWS=1.0,Azure=10.0),aws=2.48,azure=10.8)

def build():
    f=dict(zip(["W06-001","W06-002","W06-003","W06-004","W06-005","W07-001","W07-002","W07-003","W07-004","W39-001","W39-002","W39-003","W39-004","W39-005"],
        [json_order,xml_identity,multipart,content_type,json_types,html_attrs,dom_diff,contexts,dom_actor,aws_logs,aws_types,azure_sum,azure_detection,compare_products]))
    return {"WAF-"+k:v() for k,v in f.items()}
