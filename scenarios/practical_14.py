"""Fourteenth practical batch: WAF scoring, limits, inspection gaps and counts (W32-W38).
Detection-only and compressed-body results follow ModSecurity 2.9.7."""
import math

T="\n".join
POINT=dict(CRITICAL=5,ERROR=4,WARNING=3,NOTICE=2)
REQ={"k1":[("920350","WARNING",1,"in")],"k2":[("920320","NOTICE",1,"in"),("920350","WARNING",1,"in")],"k3":[("942200","CRITICAL",2,"in"),("920350","WARNING",1,"in")],"k4":[("942100","CRITICAL",1,"in"),("942190","CRITICAL",1,"in"),("920320","NOTICE",1,"in")],"k5":[("920320","NOTICE",1,"in"),("951120","CRITICAL",1,"out")],"k6":[("920320","NOTICE",1,"in"),("920280","NOTICE",1,"in")]}
def scoring():
    f={}
    for k,rs in REQ.items():
        s=lambda d,pl:sum(POINT[v] for _,v,p,x in rs if x==d and p<=pl)
        f[k]=(s("in",1),s("in",2),s("out",1),"차단" if s("in",1)>=5 else "응답 차단" if s("out",1)>=4 else "통과")
    return T(["[CRS 설정]","심각도별 점수: CRITICAL 5, ERROR 4, WARNING 3, NOTICE 2","인바운드 임계값 5, 아웃바운드 임계값 4. 합계가 임계값 이상이면 막음","탐지 수준(detection paranoia level) 2, 차단 수준(blocking paranoia level) 1","  → 수준 2의 규칙도 검사하고 로그를 남기지만, 막을지 정하는 점수에는 수준 1 규칙만 더함","요청 규칙은 인바운드, 응답 규칙은 아웃바운드에 따로 더함. 조기 차단은 사용하지 않음","","[요청별로 일치한 규칙]","요청  규칙 번호  심각도    수준  방향",*[f"{k}    {r}     {s:<8}  {p}     {'요청' if d=='in' else '응답'}" for k,rs in REQ.items() for r,s,p,d in rs],"","[자료]","- 951120은 응답 본문에 DB 오류 문구가 있을 때 일치","","[관제원 의견]","\"k3은 CRITICAL이 있으니 8점으로 차단됐습니다. k5는 인바운드가 2점이니 문제없습니다. k6은 5점 미만이므로 안전합니다.\""]),f

def engine_mode():
    rows=[("g1","/contact","DETECTION_ONLY","없음",200,"문의 88121 생성",15),("g2","/item","DETECTION_ONLY","없음",500,"SQL 문법 오류",10),("g3","/admin/users","ENABLED","Intercepted (phase 2)",403,"기록 없음",10),("g4","/item","DETECTION_ONLY","없음",403,"앱의 권한 검사에서 거부",5),("g5","/admin/login","ENABLED","Intercepted (phase 2)",403,"기록 없음",5),("g6","/board","DETECTION_ONLY","없음",200,"글 5512 저장",5)]
    return T(["[ModSecurity 설정]","SecRuleEngine DetectionOnly","<Location /admin>","  SecRuleEngine On","</Location>","인바운드 임계값 5. 합계가 임계값 이상이면 규칙 949110이 기록을 남기고 차단을 요청함","","[949110이 기록된 요청 여섯 건. 감사 로그의 끝부분과 응답, 앱 로그]","id  주소            Engine-Mode      Action                 응답  앱 로그                     합계",*[f"{i}  {u:<14}  {m:<14}  {a:<21}  {s}   {p:<18}  {n}점" for i,u,m,a,s,p,n in rows],"","[대시보드의 집계]","949110 기록 6건 = 차단 6건. 월간 보고서에도 같은 방법으로 \"차단 18,400건\"이라고 적음","","[팀장 의견]","\"공격 여섯 건을 모두 막았으니 DetectionOnly로 두어도 충분합니다.\""]),dict(blocked=["g3","g5"])

def threshold():
    day=lambda k:round(902*k/200)
    return T(["[변경] 12월 1일 인바운드 임계값을 5에서 10으로 올림. 목적은 고객의 불편 신고를 줄이는 것","","           하루 평균 차단   오탐 신고","변경 전    1,240건          38건","변경 후      310건           9건","변경 뒤 점수 5~9로 통과한 요청은 하루 902건","","[902건에서 무작위로 뽑은 200건의 검토]","                                공격   정상   판단 불가","게시판 글쓰기의 content, 941 계열   0     118    2","검색의 q, 942 계열                  9      31    8","그 밖의 화면                        5      22    5","합계                               14     171   15","","[공격 14건의 결과]","13건은 앱이 거부. 1건은 검색에서 DB 쿼리의 구조가 바뀐 기록이 있음","","[자료]","- 게시판 글쓰기는 관리자가 쓰는 HTML 편집기. 저장할 때 정화 라이브러리를 거침","- 검색은 문자열로 SQL을 만드는 코드가 남아 있음","","[고객지원팀 의견]","\"불편 신고가 76% 줄었으니 성공입니다. 임계값 10을 유지합시다.\"","[보안팀 의견]","\"위험하니 오늘 바로 5로 되돌립시다.\""]),dict(attack=day(14),board=day(120),search=day(48),other=day(32),normal_left=day(53))

def websocket():
    sec=(58*60+40)-(20*60+5)
    return T(["[WAF]","16:20:05 GET /ws/orders 101 Upgrade=websocket user=guest81 ALLOW","16:58:40 연결 종료. 받은 양 12KB, 보낸 양 48MB","WAF는 연결을 맺는 요청만 검사하고, 그 뒤의 메시지는 기록하지 않음","","[WebSocket 서버의 통계]","연결마다 보낸 메시지 수만 남김. guest81의 연결: 100,400건","같은 날 다른 손님 계정 312개: 연결 시간 평균 35분, 보낸 메시지 40~260건","","[코드]","def on_subscribe(ws, message):","    channel = message[\"channel\"]          # 예: orders:guest81","    subscribers[channel].add(ws)","    for row in db.query(\"select * from orders where channel like %s\", [message.get(\"since\", channel)]):","        ws.send(json.dumps(row))","","[DB]","orders 표 전체 102,300행, 한 행을 JSON으로 만들면 평균 480바이트","16:20~16:58 orders 조회가 평소의 3배. DB 접속 계정은 모두 ws-app","","[자료]","- 손님 계정은 자신의 주문만 볼 수 있어야 함","","[관제원 의견]","\"WAF가 ALLOW했고 메시지 기록이 없으니 유출을 판단할 수 없습니다. 다른 자료가 나올 때까지 보류합니다.\""]),dict(seconds=sec,mb=100400*480/1e6)

def limiter():
    return T(["[10:00~10:10의 기록]","GET /search    API 키 하나가 분당 12,000건. 키당 한도는 분당 600건","               분당 600건은 앱으로 전달, 11,400건은 WAF가 429로 응답","               응답 시간 0.12초(평소 0.11초)","POST /checkout 초당 30건(평소와 같음). 응답 시간 9.0초(평소 0.4초), 오류 502 12%","","[/checkout 한 건의 추적]","전체 9.0초 = 재고 확인 0.1초 + 결제사 API 8.7초 + 주문 저장 0.2초","","[자원]","앱 CPU 30%(평소 28%), WAF CPU 45%","/checkout을 처리하는 작업자 200개 중 200개 사용(평소 12개). /search는 다른 작업자 묶음을 사용","","[외부]","10:01 결제사 상태 페이지 \"API 지연\"","","[자료]","- 결제사 API를 기다리는 제한 시간은 30초","- 이 API 키는 제휴사의 가격 비교 서비스. 09:58에 새 버전을 배포함","","[운영자 의견]","\"검색 공격 때문에 결제가 느려졌습니다. 속도 제한이 뚫렸으니 한도를 분당 60건으로 낮추고 키를 폐기합시다.\""]),dict(busy=30*9.0,normal=30*0.4,fix=30*2.3)

def cve_scan():
    return T(["[WAF] 13:05 같은 요청이 사내 공인 IP 60개로 들어옴","GET /cgi/export?tpl=…   규칙 \"CVE-XXXX-1001 exploit attempt\"   출발지 198.51.100.200","","[취약점 공지]","제품 AcmeReport 5.0.0~5.3.2의 /cgi/export. 5.3.3에서 수정. Windows 판만 해당. 성공하면 응답 헤더 X-Report-Job에 작업 번호가 붙음","","[다섯 자산의 기록]","id  운영체제  설치된 제품과 버전        WAF 조치  응답  응답 헤더","n1  Linux     AcmeReport 없음(자체 개발 앱)  COUNT     404   특이 사항 없음","n2  Windows   AcmeReport 5.3.1         COUNT     200   X-Report-Job: 7731","n3  Windows   AcmeReport 5.3.3         COUNT     200   특이 사항 없음","n4  Linux     AcmeReport 5.2.0         COUNT     500   특이 사항 없음","n5  Windows   AcmeReport 5.0.4         BLOCK     403   WAF가 응답","나머지 55개  자산 목록에 등록된 것 48개(AcmeReport 없음), 등록되지 않은 것 7개. 응답은 모두 404 또는 연결 안 됨","","[자료]","- n5는 사내망에서 WAF를 거치지 않고 접속할 수 있음","","[관제원 의견]","\"규칙 이름이 exploit attempt이고 60대가 공격받았으니 60대 모두 침해된 것으로 보고합니다. n5는 막았으니 조치가 필요 없습니다.\""]),{}

LIMIT=8192
BODY=[("r1",21300,9400,40),("r2",2048,300,40),("r3",9000,8100,40),("r4",9000,8170,40),("r5",30100,None,0)]
def body_limit():
    f={i:("이상 없음" if p is None else "차단" if p+n<=LIMIT else "통과") for i,s,p,n in BODY}
    return T(["[AWS WAF(ALB에 연결). 본문은 처음 8,192바이트까지만 검사]","규칙 BodySQLi: 대상 Body, OversizeHandling=CONTINUE, 조치 BLOCK. 40바이트짜리 SQL 구문 전체가 검사 범위 안에 있어야 일치한다고 가정","","[요청 POST /import]","id  본문 크기   SQL 구문의 시작 위치   WAF 결과",*[f"{i}  {s:>6,}바이트  {'없음' if p is None else format(p,',')+'번째':<10}         {'ALLOW' if f[i]!='차단' else 'BLOCK'}" for i,s,p,n in BODY],"","[하루의 정상 /import 요청 1,900건]","8,192바이트 이하 1,580건 / 8,193~65,536바이트 308건 / 65,536바이트 초과 12건","","[바꿀 수 있는 설정]","A  OversizeHandling을 MATCH로 변경: 한도를 넘는 본문은 규칙에 일치한 것으로 보고 차단","B  검사 한도를 64KB(65,536바이트)로 올림. 추가 요금이 있음","C  B를 적용하고 OversizeHandling도 MATCH로 변경","","[자료]","- /import의 앱 코드는 본문의 값을 문자열로 이어 SQL을 만듦","","[담당자 의견]","\"r1이 ALLOW인 것은 SQL 인젝션이 아니기 때문입니다. 규칙은 r2를 막았으니 정상입니다.\""]),f

def compressed():
    return T(["[POST /upload 네 건. 모두 WAF ALLOW, 일치한 규칙 없음]","id  Content-Encoding  Content-Length   앱이 풀어낸 크기","d1  없음                    48,200        48,200","d2  gzip                    31,000       179,800","d3  gzip                     5,120     1,900,000","d4  gzip                 2,000,000   (앱 메모리 부족으로 종료)","","[WAF 제품 설명서]","\"압축 본문은 정책의 decompress 옵션이 켜져 있을 때만 풀어서 검사한다. 검사 한도는 풀어낸 크기로 1MB다.\"","현재 정책의 decompress 값은 확인하지 않음","","[시험. 같은 SQL 구문을 넣은 요청]","압축하지 않은 요청   403","gzip으로 압축한 요청  200, 앱에 도달","","[앱 코드]","data = gzip.decompress(request.get_data())","rows = parse(data)","","[자료]","- 이 화면으로 올리는 정상 CSV의 압축률은 5~8배","- d3을 푼 내용은 1,899,000바이트까지 글자 A가 반복되고 그 뒤에 다른 내용이 있음","","[담당자 의견]","\"네 건 모두 규칙에 걸리지 않았고 d3은 5KB밖에 안 되니 안전합니다.\""]),dict(ratio={"d2":179800/31000,"d3":1900000/5120})

def tls_gap():
    return T(["[최근 30일의 WAF 탐지]  shop 412건, blog 388건, bank-api 0건","","[연결 방식]","shop, blog  WAF에서 TLS를 끝냄","bank-api    TLS를 풀지 않고 그대로 전달. 백엔드에서 끝냄. 은행 단말은 클라이언트 인증서로 접속(mTLS)","","[bank-api의 WAF 로그에 있는 값]  src, dst, SNI, bytes. 경로와 상태 코드는 비어 있음","","[bank-api 백엔드 로그 30일]","스캐너로 보이는 요청 356건. 응답 404 351건, 200 5건","  200인 요청: GET /healthz 3건(12바이트), GET /actuator/env 2건(41KB)","정상 은행 단말의 요청 182,000건","","[자료]","- /actuator/env는 앱의 설정값과 환경 변수를 보여주는 관리 주소. 비밀번호는 가려지지만 내부 주소와 키 이름이 보임","- 백엔드는 클라이언트 인증서를 요구하지만 없어도 연결을 끊지 않도록 설정됨(optional)","","[보고서 초안]","\"bank-api는 30일 동안 공격이 0건으로 세 서비스 중 가장 안전합니다.\"","[개선안] \"bank-api도 다른 서비스처럼 WAF에서 TLS를 끝내겠습니다.\""]),{}

def counts():
    exp=118900*.8+1100
    return T(["[같은 1시간의 요청 수]","CDN  120,000 (모든 요청을 기록)","WAF   96,300 (허용한 요청은 80%만 무작위로 기록, 차단한 요청은 모두 기록. 차단 1,100건)","앱   118,937 (모든 요청을 기록)","","[요청 ID]","CDN이 붙인 ID를 WAF와 앱이 함께 기록","앱 로그 중 CDN의 ID가 없는 요청 37건. 출발지는 모두 198.51.100.200, 접속한 주소는 원본 서버의 공인 IP","","[구성]","이용자 → CDN → WAF → 앱. 원본 서버의 방화벽은 80, 443을 모두에게 허용","CDN과 앱 사이에서 시간 초과로 사라진 요청 0건(CDN 오류 통계)","","[37건의 내용]","GET /admin/export 31건 403, POST /login 6건 401","","[분석가 두 명의 의견]","가 \"앱이 WAF보다 22,637건 많으므로 2만 건이 넘는 우회가 있었다.\"","나 \"WAF의 표본 추출로 설명되고 차이가 오차 안이므로 우회는 없었다.\""]),dict(expected=exp,sd=math.sqrt(118900*.8*.2))

def build():
    f={"W37-001":scoring,"W37-002":engine_mode,"W37-004":threshold,"W32-004":websocket,"W33-003":limiter,"W34-001":cve_scan,"W35-002":body_limit,"W35-003":compressed,"W35-004":tls_gap,"W38-003":counts}
    return {"WAF-"+k:v() for k,v in f.items()}
