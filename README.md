# cybersecurity-benchmark

보안 분석 LLM을 평가하는 한국어 벤치마크입니다. WAF, EDR, 공통 보안 지식과 증거 기반 판단 능력을 rubric으로 채점합니다.

> **1,000문항 공개 초안**입니다. 정답도 공개하므로 미공개 시험으로 사용할 수 없습니다. 독립 전문가 검토와 인용문 공개 권리 검토가 남아 있습니다.

## Sol과 Luna의 전체 문항 평가

[결과 HTML 내려받기](https://github.com/nagi930/cybersecurity-benchmark/raw/refs/heads/main/experiments/all-items/results.html)　[전체 분석](experiments/all-items/)　[세부 역량 490개](experiments/all-items/by_competency.csv)　[재현 절차](experiments/all-items/method.md)

HTML을 내려받아 브라우저에서 열면 목록에 각 질문과 네 점수가 표시됩니다. 질문을 선택하면 출처, 판단 근거, 모범답안, 채점 항목, 네 응답과 평가 메모를 볼 수 있습니다.

| 추론 대상 | v3.1 평균 | v3.2 평균 | 변화 | 상승 / 동점 / 하락 |
|---|---:|---:|---:|---:|
| Sol | 8.846 | 8.690 | −0.156 | 113 / 683 / 204 |
| Luna | 7.975 | 7.842 | −0.133 | 201 / 545 / 254 |

각각 1,000문항의 10점 평균입니다. 일반 900문항의 새 응답과 고난도 100문항의 기존 응답을 합쳐 4,000건을 독립 블라인드 채점했습니다. 60문항의 답변 240건을 별도로 재채점했습니다. 두 모델 모두 이번 비교에서 v3.1의 평균이 높았습니다. 고난도 결론 일치율은 별도 지표입니다.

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
