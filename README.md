# cybersecurity-benchmark

## 계층별 보안관제 평가 초안

[850문항과 재현 방법](dataset/soc3000/levels/README.md) / [문항별 검토 화면](dataset/soc3000/levels/SOC-Levels.html)

126개 주제에서 L1은 사실, L2는 원리, L3는 사건 판단, L4는 업무 처리를 독립적으로 평가합니다. 다음 실측 결과는 기존 3,000문항 세트의 결과입니다.

## 보안관제 실무 평가

[HTML 내려받기](https://github.com/nagi930/cybersecurity-benchmark/raw/refs/heads/main/dataset/soc3000/SOC-3000.html)　[전체 데이터와 검증 코드](https://github.com/nagi930/cybersecurity-benchmark/raw/refs/heads/main/dataset/soc3000/SOC-3000.zip)　[EL5 평가와 채점 방식](dataset/soc3000/)

3,000문항 중 EL5 299건을 담당자 질문 179건과 관제 에이전트 작업 120건으로 구성했습니다. 실무를 가정한 합성 사례입니다. HTML에서 문항을 선택하면 원문, 모범 답안, 근거와 출처, Sol과 Luna의 응답, 항목별 채점, 실제 요청과 응답 JSON을 볼 수 있습니다.

| 요청 유형 | 모델 | 문항 | 평균 / 10 | 전체 만점 | 결론 만점 | 후속 조치 만점 |
|---|---|---:|---:|---:|---:|---:|
| 전체 | Sol | 299 | 9.92 | 276건 (92.3%) | 298건 (99.7%) | 286건 (95.7%) |
| 전체 | Luna | 299 | 8.98 | 123건 (41.1%) | 255건 (85.3%) | 239건 (79.9%) |
| 담당자 질문 | Sol | 179 | 9.94 | 169건 (94.4%) | 179건 (100.0%) | 174건 (97.2%) |
| 담당자 질문 | Luna | 179 | 9.34 | 97건 (54.2%) | 167건 (93.3%) | 158건 (88.3%) |
| 에이전트 작업 | Sol | 120 | 9.88 | 107건 (89.2%) | 119건 (99.2%) | 112건 (93.3%) |
| 에이전트 작업 | Luna | 120 | 8.46 | 26건 (21.7%) | 88건 (73.3%) | 81건 (67.5%) |

Luna는 전체 299건 중 123건 (41.1%)에서 10점을 받았습니다. 담당자 질문의 만점률은 54.2%, 에이전트 작업은 21.7%입니다. 결론과 대상 범위를 정확히 짚은 답변은 255건 (85.3%)입니다. 두 유형은 사건 구성과 요구 범위가 달라 문체만의 효과로 해석할 수 없습니다.

[요청 JSONL](dataset/soc3000/el5_messages.jsonl)　[모델별 응답 JSONL](dataset/soc3000/el5_responses.jsonl)　[문항별 채점](dataset/soc3000/el5_scores.csv)　[세부 통계](dataset/soc3000/el5_stats.csv)

ZIP을 풀고 해당 폴더에서 Python 3.11로 python -B verify.py를 실행하면 입력과 채점 결과를 검증합니다. 아래 CLI 설명은 저장소에 함께 제공하는 개발용 자료를 대상으로 합니다.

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
