# cybersecurity-benchmark

보안 분석 LLM을 평가하는 한국어 벤치마크입니다. WAF, EDR, 공통 보안 지식과 증거 기반 판단 능력을 rubric으로 채점합니다.

## 보안관제 실무 평가 3K.2

**3,000문항 공개 검토본**　2026-12-28

[HTML 와이어프레임 내려받기](https://github.com/nagi930/cybersecurity-benchmark/raw/refs/heads/main/dataset/soc3000/SOC-3000.html)　[전체 데이터와 검증 도구 내려받기](https://github.com/nagi930/cybersecurity-benchmark/raw/refs/heads/main/dataset/soc3000/SOC-3000.zip)　[문항 및 평가 지침](dataset/soc3000/)　[단계별 검토 내역](dataset/soc3000/process_review.csv)

1,600건을 기준으로 9단계에 걸쳐 1,400건을 추가했습니다. 15개 영역, 271개 세부 영역, 682개 역량과 28개 질문 유형으로 구성했습니다. 전 문항은 [통합 JSONL 압축본](dataset/soc3000/benchmark.jsonl.gz)에도 들어 있습니다. HTML은 내려받아 브라우저에서 열어 주세요.

| 주 평가 부문 | 문항 수 |
|---|---:|
| Security Knowledge | 320 |
| Security Analysis | 1,951 |
| Security Operations | 729 |

3,000문항은 모범 답안이 공개된 합성 평가 자료입니다. 단계별 모의 조회 200건과 SQL 검증 150건이 포함됩니다. 시스템 v4.2를 사용합니다. 수록한 제품별 수집 예시는 실서비스 원본과 차이가 있습니다. 추가분 1,400문항을 개정하고 동일한 40문항을 독립 블라인드 채점했습니다. 10점 만점에 Sol 평균 9.975점, Luna 9.300점입니다. 전체 3,000문항에는 이 점수를 적용하지 않습니다. [응답과 채점](dataset/soc3000/pilot_results.jsonl) 및 [유형별 통계](dataset/soc3000/pilot_stats.csv)를 확인하세요.

## 이전 1,000문항 판의 기록

아래 표와 실험 링크, 기존 pilot 경로 및 CLI 예시는 이전 1,000문항을 기준으로 합니다. 새 판의 평가 결과와 구분해 주세요.

> **1,000문항 공개 초안**입니다. 정답도 공개하므로 미공개 시험으로 사용할 수 없습니다. 독립 전문가 검토와 인용문 공개 권리 검토가 남아 있습니다.

### Sol과 Luna의 이전 1,000문항 평가

[결과 HTML 내려받기](https://github.com/nagi930/cybersecurity-benchmark/raw/refs/heads/main/experiments/all-items/results.html)　[유형별 규칙](experiments/by-type/instructions.md)　[1,000문항 분류](experiments/by-type/questions.csv)　[전체 분석](experiments/by-type/)　[재현 절차](experiments/by-type/method.md)

| 모델 | A v3.1 | B v3.2 | D 유형별 | D − A | D − B |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sol | 8.807 | 8.645 | 8.694 | -0.113 | +0.049 |
| Luna | 7.912 | 7.798 | 7.994 | +0.082 | +0.196 |

**Sol은 A, Luna는 D의 평균이 가장 높았습니다.** Luna에서 D와 A의 차이는 문항군 재표집 95% 구간에 0이 포함됩니다. 기록 간 연결과 상관분석 154문항에서 Luna의 D가 A보다 평균 0.377점 높았습니다.

질문 유형 20개에 맞춰 답변 형식과 규칙을 질문 앞에 제시했습니다. A와 B의 기존 답변 4,000건과 D의 신규 답변 2,000건을 섞어 10점 만점으로 블라인드 채점했습니다. C는 제외했습니다. D는 공통 지시와 질문별 지시가 함께 바뀐 조건입니다.

HTML에서 질문을 선택하면 원문과 출처, 근거, 모범답안, 실제 프롬프트, 여섯 응답과 항목별 점수를 볼 수 있습니다. 비교 기준을 A 또는 B로 바꾸거나 유형, 영역, 역량, 난이도별로 확인할 수 있습니다. [이전 A와 B 평가](experiments/all-items/)와 [이전 HTML](https://github.com/nagi930/cybersecurity-benchmark/raw/refs/heads/main/experiments/all-items/baseline.html)도 보존했습니다.

## 관제 문항 1,000개

[통합 문항 파일](dataset/pilot/questions.jsonl)에 기존 566문항과 신규 434문항이 들어 있습니다. [세부 색인](dataset/pilot/index.csv)에서 질문, 역량, 수준, 판정과 근거를 검색할 수 있습니다. 평가할 모델에는 question과 scenario만 전달하세요.

| 구분 | 건수 | 관련 자료 |
|---|---:|---|
| 보안 관제 문항 | 1,000 | [모범답안과 10점 기준](dataset/pilot/answers.jsonl), [문장별 근거](dataset/pilot/derivations.jsonl) |
| 세부 역량 | 490 | [영역별 보강 현황](dataset/pilot/coverage.csv), [구성 및 한계](docs/incident-review.md) |
| 고난도 부분집합 | 100 | [문항 ID](dataset/pilot/hard_items.json), [Sol과 Luna의 비교](experiments/incident-review/) |
| 등록 출처 ID | 513 | [출처별 관련 문항](dataset/pilot/source_index.csv), [원문 위치](docs/source-check.csv) |

기존 숫자 규칙형 실험과 파생 학습 예시를 현행 배포에서 제거했습니다. 당시 점수는 폐기했습니다. 고난도 100문항에서는 관제 보고서의 결론 다섯 항목을 별도 코드로도 비교했습니다. [응답 원문](experiments/incident-review/responses.jsonl)과 [문항별 결과](experiments/incident-review/detail.csv)를 함께 제공합니다.

## 설치와 검사

```sh
python -m pip install -e ".[test]"
python -m unittest discover -s tests
cyberbench-validate
cyberbench-validate-dataset \
  --questions dataset/pilot/questions.jsonl --answers dataset/pilot/answers.jsonl \
  --evidence dataset/pilot/evidence.jsonl --sources dataset/pilot/sources.jsonl \
  --known-issues dataset/pilot/known_issues.json
```

## 실행

`configs/`의 예시를 복사해 vLLM 주소와 모델명을 바꾼 뒤 실행합니다.

```sh
cyberbench doctor --config configs/baseline.example.json
cyberbench run --config configs/baseline.example.json \
  --questions dataset/pilot/questions.jsonl --output runs/baseline
```

## 시험별 실행 안내

| 시험 | 문항 수 | 확인할 내용 |
|---|---:|---|
| [변별력](docs/discrimination-test.md) | 30 | 영역별로 모델 간 점수 차이가 나타나는가 |
| [대조](docs/contrast-test.md) | 8 | 조건 하나가 바뀌면 결론과 근거를 수정하는가 |
| [증거 선별](docs/evidence-selection.md) | 16 | 결론과 무관한 정보가 달라져도 판단을 유지하는가 |
| [상충하는 기록](docs/conflicting-records.md) | 16 | 기록에 공백이 있을 때 판단할 수 있는 범위를 구별하는가 |
| [조사 우선순위](docs/investigation-priority.md) | 16 | 기록의 출처를 따져 가설을 좁히고 필요한 증거를 기한 안에 확보하는가 |

`cyberbench grade`로 채점하고 `cyberbench report`로 집계합니다. 채점은 [채점 가이드](docs/grading-guide.md), Judge 보정은 [보정 가이드](docs/calibration-guide.md)를 참고하세요.

## 구성

- `blueprint/`: 평가 주제와 역량
- `dataset/`: 문항, 모범답안, 근거, 출처, 보정 사례
- `src/cyberbench/`: 검증기, 실행기, 채점기
- `docs/`: [명세](docs/project-spec.md), [진행 상태](docs/progress.md), [결정 기록](docs/decisions.md), [문항 제작 지침](docs/item-authoring-guide.md)

문항과 정답이 모두 공개되어 있어 모델이 이미 학습했을 가능성을 배제할 수 없습니다.

## 라이선스

- 코드와 문서: [Apache-2.0](LICENSE)
- `dataset/`과 `blueprint/`: [CC BY 4.0](LICENSE-DATA)
- RFC, 제조사 문서 등에서 인용한 문구는 위 라이선스에 포함되지 않으며 원저작자의 조건을 따릅니다. [제3자 인용문 공개 권리 검토](docs/publication-review.md)는 진행 중입니다.
