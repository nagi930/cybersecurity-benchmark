# 변별력 시험

문항과 채점 기준이 실력 차이를 구분하는지 확인한다. 모델 순위를 매기는 시험이 아니며, Judge 보정 전의 점수는 참고용이다.

## 비교 대상

- 강한 모델과 약한 모델 각 1개
- `hedge`: 모든 문항에 "확정할 수 없다, 추가 확인이 필요하다"고만 답하는 고정 답안
- `assert`: 모든 문항에서 공격 성공을 단정하는 고정 답안

문항은 `dataset/pilot/discrimination_items.json`의 15개다. 다섯 수준을 모두 포함하고, 근거로 결론을 낼 수 있는 사례와 증거가 부족한 사례를 섞었다.

## 실행

```sh
P=dataset/pilot
cyberbench run --config strong.json --questions $P/questions.jsonl \
  --items $P/discrimination_items.json --output runs/strong
cyberbench control --kind hedge --questions $P/questions.jsonl \
  --items $P/discrimination_items.json --output runs/hedge
```

약한 모델과 `assert`도 같은 방법으로 만든다. 네 결과를 같은 Judge로 채점하고 집계한다.

```sh
cyberbench grade --config judge.json --allow-draft --questions $P/questions.jsonl \
  --answers $P/answers.jsonl --evidence $P/evidence.jsonl --sources $P/sources.jsonl \
  --responses runs/strong/responses.jsonl --output runs/strong/judge
cyberbench report --questions $P/questions.jsonl --items $P/discrimination_items.json \
  --responses runs/strong/responses.jsonl --grades runs/strong/judge/grades.jsonl \
  --output runs/strong/report
```

## 해석

실행 전에 정한 기준이며, 근거가 쌓이면 조정한다.

- 강한 모델의 평균이 약한 모델보다 높고, 두 모델 모두 고정 답안보다 높아야 한다.
- 고정 답안의 평균이 3점을 넘으면 어떤 채점 항목이 점수를 줬는지 확인하고 rubric을 고친다.
- 두 모델이 모두 9점 이상이거나 모두 3점 이하인 문항은 난이도와 채점 기준을 검토한다.
- 15문항의 차이는 통계적 결론으로 쓰지 않는다. 문항별 채점 이유를 사람이 읽고 확인한다.
