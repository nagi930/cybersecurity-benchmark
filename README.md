# cybersecurity-benchmark

보안 분석 LLM을 평가하는 한국어 벤치마크입니다. WAF, EDR, 공통 보안 지식과 증거 기반 판단 능력을 rubric으로 채점합니다.

> **개발 중입니다.** 566문항 모두 초안입니다. 일부 문항으로 모델 응답을 점검했으며 전체 문항에 대한 독립 검증은 남아 있습니다. 점수를 모델 비교에 사용하지 마세요.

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
