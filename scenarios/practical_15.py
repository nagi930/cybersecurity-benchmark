"""Fifteenth practical batch: EDR processes, memory, policy and baselines (E03-E22)."""
from datetime import datetime, timedelta

T="\n".join

def core_processes():
    return T(["[파일 서버 FS-11의 프로세스. 12/24 14:00 수집. 부팅 09:00]","id  이름               pid   부모                      세션  경로                                  시작   그 밖의 기록","p1  System             4     없음                      0     없음                                  09:00  10.1.1.0/24에서 오는 TCP 445 연결을 받음","p2  system.exe         5120  explorer.exe(4400)        1     C:\\Users\\Public\\system.exe            13:12  203.0.113.8:443으로 연결","p3  smss.exe           3380  services.exe(780)         0     C:\\Windows\\smss.exe                   13:58  연결 없음","p4  smss.exe           412   System(4)                 0     C:\\Windows\\System32\\smss.exe          09:00  연결 없음","p5  csrss.exe          6044  6012(목록에 없음)          2     C:\\Windows\\System32\\csrss.exe         11:20  연결 없음","p6  Registry           108   System(4)                 0     없음                                  09:00  연결 없음","p7  smss.exe           7016  smss.exe(412)             3     C:\\Windows\\System32\\smss.exe          13:59:58  14:00:01에 종료됨","","[자료]","- 11:20과 13:59에 관리자가 원격 데스크톱으로 접속함","- p2와 p3의 파일은 서명이 없고, 나머지 파일은 Microsoft 서명이 유효함","","[신입 분석가의 판단]","\"경로가 없는 p1과 p6, 부모가 사라진 p5가 가장 수상합니다. p3은 이름이 smss.exe이고 세션 0이니 정상입니다. p4와 p7처럼 smss.exe가 여러 개인 것도 이상합니다.\""]),dict(fake=["p2","p3"])

EV=[("v1",r"C:\Users\nam\AppData\Local\Temp\7z1\upd.exe",r"C:\Windows\System32\svchost.exe -k netsvcs -p","WINWORD.EXE","없음",False),
    ("v2",r"C:\Windows\System32\svchost.exe",r"C:\Windows\System32\svchost.exe -k netsvcs -p","services.exe","Microsoft",True),
    ("v3",r"C:\Windows\System32\svchost.exe",r"C:\Windows\System32\svchost.exe","upd.exe","Microsoft",False),
    ("v4",r"C:\ProgramData\svchost.exe",r"C:\ProgramData\svchost.exe -k LocalService","services.exe","없음",False),
    ("v5",r"C:\Windows\System32\svchost.exe",r"C:\Windows\system32\svchost.exe -k UnistackSvcGroup","services.exe","Microsoft",True)]
def image_cmdline():
    return T(["[PC-41의 프로세스 생성 기록 다섯 건]",*[f"{i}  이미지  {im}\n    명령줄  {c}\n    부모    {p}    서명  {s}" for i,im,c,p,s,_ in EV],"","[지금의 예외 규칙]","if command_line.startswith(r\"C:\\Windows\\System32\\svchost.exe\"): return \"정상\"","","[결과] v1, v2, v3은 정상으로 제외. v4와 v5는 경보","","[자료]","- 14:32:08 v1 시작. 14:32:15 v1이 v3을 만들고 v3의 메모리에 코드를 씀. 14:32:16 v3이 203.0.113.44:443으로 연결","- v4는 14:33에 등록된 서비스로 시작됨","","[담당자 의견]","\"v5는 대소문자가 달라 오탐이 났으니 소문자로 바꿔 비교하면 규칙이 완성됩니다.\""]),dict(ok=[e[0] for e in EV if e[5]])

def memory_scan():
    return T(["[PC-44의 app.exe. pid 3312, 09:00 시작]","","[방화벽] app.exe → 203.0.113.77:443","09:58:05.2 시작, 0.5초   09:59:05.1 시작, 0.5초   10:00:05.3 시작, 0.5초   10:01:05.2 시작, 0.5초","","[EDR 메모리 검사 1회]","10:00:20.0~10:00:24.0에 1.2GB를 차례로 읽음. 프로세스를 멈추지 않음","실행 가능한 사적 메모리 없음, 악성 패턴 일치 없음. 85MB는 읽기 실패","","[메모리 이벤트(운영체제가 기록)]","10:00:05.2 app.exe  0x1f0000~0x231fff  읽기, 쓰기 → 읽기, 실행으로 변경","10:00:05.9 app.exe  0x1f0000~0x231fff  읽기, 실행 → 읽기, 쓰기로 변경","10:01:05.1, 10:01:05.8에도 같은 변경이 반복됨","","[파일] app.exe의 서명 유효. 디스크 해시가 공급사 배포본과 일치","[비교] 같은 app.exe를 쓰는 PC 40대 가운데 203.0.113.77에 접속하는 것은 PC-44뿐. 나머지는 이런 메모리 변경이 없음","","[보고서 초안]","\"메모리 검사에서 발견된 것이 없고 파일도 정상이므로 app.exe는 깨끗합니다.\""]),dict(kb=(0x231fff-0x1f0000+1)//1024,duty=0.7/60*100)

def policy():
    return T(["[그룹 정책 GPO-SEC(PowerShell 스크립트 블록 기록 켜기). 10:00에 도메인에 연결. 강제 설정 없음]","정책 갱신 주기: 90분에 0~30분을 더한 간격","","서버  위치(OU)  OU의 설정                                       마지막 갱신 기록        12:05에 확인한 실제 값","S1    Web      다른 정책 없음                                  09:10, 10:58           켜짐","S2    DB       GPO-DB가 스크립트 블록 기록을 끔                 09:50, 11:40           꺼짐","S3    Test     상속 차단                                        09:40, 11:35           설정 없음","S4    App      다른 정책 없음                                   07:20                  설정 없음","S5    Web      다른 정책 없음                                   09:20, 11:05           켜짐","","[S5에서 확인한 것]","관리 도구가 09:30에 연 PowerShell 세션이 아직 실행 중. 11:30에 이 세션에서 명령을 실행했으나 스크립트 블록 기록이 없음","","[자료]","- 다섯 대 모두 켜져 있음. S4는 11월부터 도메인 컨트롤러에 연결하지 못했다는 오류가 이벤트 로그에 있음","- GPO-DB는 성능 때문에 2년 전에 만듦","","[보고]","\"10시에 정책을 연결했으므로 서버 다섯 대에 모두 적용됐습니다. S1이 켜져 있는 것을 확인했으니 나머지도 같습니다.\""]),dict(deadline=(datetime(2026,12,24,9,10)+timedelta(minutes=120)).strftime("%H:%M"))

def dc_scope():
    return T(["[12/22 adm-bae의 활동. 도메인 계정 SID는 S-1-5-21-…-1131]","","[DC-1]","09:01 4768 티켓 발급용 티켓 요청 성공, 출발지 10.1.1.20","09:02 4769 서비스 SRV-A$   09:15 4769 서비스 SRV-B$","14:10 4776 자격 확인 성공, 워크스테이션 이름 PC-77","","[나중에 받은 DC-2와 DC-3]","DC-2  14:22 4769 서비스 SRV-D$, 출발지 10.1.7.77   DC-3  기록 없음(정상 수집)","","[각 서버의 4624(로그온 성공). 이름이 adm-bae인 것만]","SRV-A  09:02 유형 3, 출발지 10.1.1.20, SID …-1131","SRV-A  13:40 유형 3, 출발지 10.1.1.20, SID …-1131","SRV-C  10:30 유형 3, 출발지 10.1.1.20, SID S-1-5-21-(SRV-C 고유)-1004","SRV-D  14:22 유형 3, 출발지 10.1.7.77, SID …-1131","SRV-E  14:10 유형 3, 출발지 10.1.7.77, SID …-1131, 인증 패키지 NTLM","SRV-B  4624 없음(정상 수집)","","[자료]","- 10.1.1.20은 adm-bae의 PC, 10.1.7.77은 영업팀 PC-77","- 14시 무렵 adm-bae의 자격이 도용됐다는 신고가 있음. adm-bae는 14시부터 회의 중이었음","","[보고서 초안]","\"DC-1의 기록에 따르면 adm-bae는 12월 22일에 SRV-A와 SRV-B 두 대에만 접속했습니다.\""]),dict(real=["SRV-A","SRV-D","SRV-E"],theft=["SRV-D","SRV-E"])

def drivers():
    return T(["[드라이버 네 개의 로드 기록]","id  PC     파일        서명                                                     결과","d1  PC-66  oldhw.sys   하드웨어 회사, 인증서 발급 2014-09-10, 교차 서명 CA로 연결     로드 성공","d2  PC-66  tool.sys    도구 회사, 인증서 발급 2017-03-02, 교차 서명 CA로 연결         로드 실패","d3  PC-66  cpuz.sys    하드웨어 회사, 개발자 포털 서명                               로드 성공","d4  PC-71  cpuz.sys    d3과 같은 파일                                                 로드 실패","","[두 PC의 설정]","PC-66  Windows 11 새로 설치, 보안 부팅 켜짐, 메모리 무결성(HVCI) 꺼짐, 취약 드라이버 차단 목록 꺼짐","PC-71  Windows 11 새로 설치, 보안 부팅 켜짐, 메모리 무결성 켜짐, 취약 드라이버 차단 목록 켜짐","","[자료]","- Windows의 규칙: 새 커널 드라이버는 개발자 포털 서명이 필요함. 예외로 2015-07-29 이전에 발급되고 지원되는 교차 서명 CA로 이어지는 인증서는 허용함","- cpuz.sys의 이 버전은 임의의 메모리를 읽고 쓸 수 있는 알려진 취약점이 있고 차단 목록에 있음","- PC-66: 11:05:20 d1 로드(하드웨어 제조사의 진단 도구 설치 중). 11:40:02 d3 로드, 만든 프로세스 C:\\Users\\Public\\k.exe. 11:40:09 EDR 센서의 보호 기능이 꺼짐","","[분석가 의견]","\"2015년 이전의 교차 서명은 Windows 11에서 로드될 수 없으므로 d1의 경보는 오류입니다. d3은 Microsoft의 개발자 포털 서명이 있으니 안전합니다.\""]),{}

def argv(line):
    """Split a Windows command line with the C runtime rules (program name handled the same way)."""
    out=[];i=0;n=len(line)
    while i<n:
        while i<n and line[i] in " \t":i+=1
        if i>=n:break
        cur="";q=False
        while i<n and (q or line[i] not in " \t"):
            b=0
            while i<n and line[i]=="\\":b+=1;i+=1
            if i<n and line[i]=='"':
                cur+="\\"*(b//2)
                if b%2:cur+='"'
                else:q=not q
                i+=1
            else:
                cur+="\\"*b
                if i<n and (q or line[i] not in " \t"):cur+=line[i];i+=1
        out.append(cur)
    return out
CMDS=[r'cp.exe "D:\My Data\a.txt" "E:\out\"',r'cp.exe "D:\My Data\a.txt" E:\out\ '.strip(),r'cp.exe "D:\My Data\a.txt" "E:\out\\"',r'cp.exe D:\My Data\a.txt E:\out\ '.strip(),r'cp.exe D:\H"R"\salary.xlsx E:\out\ '.strip()]
def quoting():
    res=["대상 경로가 잘못됨","성공","성공","인자가 너무 많음","성공"]
    return T(["[도구 cp.exe는 첫 번째 인자(원본)를 두 번째 인자(대상)로 복사. C 런타임의 일반 규칙으로 인자를 나눔]","- 큰따옴표로 묶은 부분의 공백은 인자를 나누지 않음","- 역슬래시 바로 뒤의 큰따옴표는 글자로 봄. 역슬래시 두 개 뒤의 큰따옴표는 역슬래시 하나와 묶음의 끝으로 봄","- 큰따옴표는 인자의 가운데에 나올 수도 있고, 그 표시는 값에서 빠짐","","[실행한 명령과 결과]",*[f"c{i}  {c}\n    {r}" for i,(c,r) in enumerate(zip(CMDS,res),1)],"","[탐지 규칙]","R1  명령줄을 공백으로 나누어 두 번째 조각이 D:\\My Data로 시작하면 경보","R2  명령줄에 D:\\HR\\이 들어 있으면 경보","","[결과] 다섯 명령 모두 경보 없음","","[담당자 의견]","\"규칙에 걸리지 않았으니 민감한 폴더를 복사한 명령은 없습니다.\""]),{f"c{i}":argv(c) for i,c in enumerate(CMDS,1)}

def rmt():
    return T(["[관리 도구 rmt.exe의 90일 기준선]","실행 위치 ADM-1, ADM-2 / 계정 adm-a, adm-b, adm-c / 평일 08~20시 / 하루 대상 평균 25대, 최대 60대 / 명령은 재고 조회와 패치 설치","","[이번 주의 실행]","u1  화 10:20  ADM-1   adm-b  대상 31대    명령: 패치 설치","u2  토 23:10  ADM-2   adm-a  대상 140대   명령: 패치 설치","u3  수 11:05  PC-118  adm-c  대상 4대     명령: 프로그램 실행 C:\\Windows\\Temp\\a.exe","u4  목 14:30  ADM-1   adm-b  대상 28대    명령: 백신 서비스 중지, C:\\Windows\\Temp\\a.exe 복사","u5  금 15:00  ADM-2   adm-a  대상 63대    명령: 재고 조회","","[자료]","- CHG-9402: 긴급 패치. 토요일 22~24시, 140대, 담당 adm-a","- PC-118은 영업팀 PC. adm-c는 이번 주 휴가","- u4의 시각에 adm-b는 ADM-1에 10.2.4.18에서 원격으로 접속. 평소 접속하는 주소는 10.2.0.7","- 이번 주에 새 지점 서버 5대가 추가됨","","[자동 탐지 결과]","기준선을 벗어난 u2, u3, u5에 경보. u1과 u4는 정상","","[관제원 의견]","\"u2와 u5는 대상 수가 최대를 넘으니 침해이고, u4는 위치와 계정, 시간, 대상 수가 모두 기준선 안이니 볼 필요가 없습니다.\""]),{}

def build():
    f={"E03-001":core_processes,"E04-003":image_cmdline,"E06-004":memory_scan,"E15-003":policy,"E15-004":dc_scope,"E17-002":drivers,"E18-001":quoting,"E22-003":rmt}
    return {"EDR-"+k:v() for k,v in f.items()}
