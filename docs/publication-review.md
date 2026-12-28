# 제3자 인용문 공개 권리 점검

2026-12-28 기준으로 직접 인용 기록 907건을 출처 ID 513개에 연결했습니다. 현재 등록한 출처 ID 513개 모두 공개 권리 검토가 남아 있습니다. 출처의 `verified`는 원문 대조 상태입니다. 제3자 인용문에는 저장소의 CC BY 4.0을 일괄 적용하지 않습니다.

**현재 공개본도 검토 대상입니다.** 릴리스 검사는 이미 공개된 내용을 숨기지 않습니다. 우선 공개 근거가 불명확한 인용을 검토하고, 근거를 확보하기 어려우면 해당 인용의 삭제 또는 대체와 연결된 채점 기준의 재검증을 함께 검토합니다.

## 먼저 확인할 출처

아래는 발행처 안내를 기준으로 정리한 검토 순서입니다. 각 문서의 개별 고지와 실제 인용 범위를 확인해야 합니다. 인용 건수는 근거 ID 기준입니다.

| 발행처와 확인할 조건 | 출처 | 인용 | 문서별 확인 사항 |
|---|---:|---:|---|
| [Microsoft Learn](https://learn.microsoft.com/en-us/legal/termsofuse) | 133 | 198 | 웹 문서 사용 조건에 공개 게시 제한이 있습니다. 개별 문서의 별도 라이선스와 원본 저장소의 적용 범위를 확인합니다. |
| [MITRE ATT&CK](https://attack.mitre.org/resources/legal-and-branding/terms-of-use/) | 95 | 112 | 복제 조건에 명시된 저작권 표시와 라이선스가 배포물에 포함되는지 확인합니다. |
| [MITRE CWE](https://cwe.mitre.org/about/termsofuse.html) | 21 | 36 | CWE의 별도 저작권 표시와 라이선스 조건을 확인합니다. |
| [IETF Trust](https://trustee.ietf.org/documents/trust-legal-provisions/) | 54 | 169 | RFC별 발행 시점과 고지, 본문 및 코드의 인용 조건을 확인합니다. |
| [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/) | 34 | 55 | CC BY-SA 4.0의 저작자 표시와 변경 표시, 개작물에 대한 동일조건 적용 여부를 검토합니다. |
| [NIST](https://www.nist.gov/copyrights-disclaimers) | 7 | 62 | www와 csrc의 문서별 고지, 제3자 저작물 표시와 기술 간행물의 조건을 확인합니다. |
| 그 밖의 출처 | 169 | 275 | 원본의 버전과 발행처별 이용 조건을 확인합니다. |

## 출처별로 대조하는 방법

`python3 scripts/review_status.py --rights`를 실행하면 출처 ID, 호스트, 원문 주소, 공개 권리 상태, 인용 수와 근거 ID 목록이 CSV로 출력됩니다. 검토용 파일은 `runs/` 아래에 보관합니다. 원문은 복제하지 않습니다.

1. 근거 ID로 [인용 대조표](source-check.csv)의 위치를 찾습니다. 해당 문서와 버전의 권리 고지, 인용 범위, 필요한 표시를 확인합니다.
2. 판단 근거 URL, 적용 버전, 확인일, 검토자, 표시 및 조치 내용을 남깁니다. 한 출처에 연결된 모든 인용을 확인한 뒤에만 공개 권리 상태 변경을 검토합니다.
3. 허용 여부가 불명확하면 `pending`을 유지합니다. 배포를 제한해야 하는 자료는 `restricted`로 구분합니다. 두 상태 모두 릴리스 검사를 통과할 수 없습니다.
