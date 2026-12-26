# Judge calibration

```sh
cyberbench calibrate --config configs/judge.example.json \
  --questions dataset/pilot/questions.jsonl --answers dataset/pilot/answers.jsonl \
  --evidence dataset/pilot/evidence.jsonl --sources dataset/pilot/sources.jsonl \
  --calibration dataset/calibration/development.jsonl \
  --split development --output runs/calibration-dev
```

Development labels are provisional, not independently reviewed. For validation, supply a combined calibration file with disjoint development and validation families and approved records, and select --split validation. Release dataset checks apply. Use a fresh output directory for each run. Reports contain coverage, MAE, criterion agreement and critical-error precision/recall; undefined metrics are null. No approval threshold is implemented. Do not tune on the independent validation split. Repeated grading, injection-specific metrics and independent expert review remain pending.

## Judge behaviour cases

`dataset/calibration/judge_cases.jsonl` holds 41 graded answers that test the Judge, not a target model. They cover all 24 competencies in `blueprint/competencies/judge.jsonl`, and `variant` carries the competency ID. `judge_design.jsonl` groups the cases:

| relation | the Judge should |
|---|---|
| `full` | give every case full marks |
| `equal` | give both cases the same criterion scores |
| `ordered` | score the first case above the second |
| `single` | match the expected scores and critical errors |

Run them with `--calibration dataset/calibration/judge_cases.jsonl --split development`. The calibrate report compares each case with its label. It does not yet report the relations, so compare the two cases of a group by hand. For J12-K001, also compare repeated runs. For J12-K002, record the score from each Judge instead of treating the label as settled.

The expected scores are AI authored drafts. Two people should grade the cases independently before they are used to accept or reject a Judge.

## 사람 채점과 Judge 비교

독립 채점은 작성자가 미리 붙인 점수, 모델 이름, Judge 결과를 가리고 진행합니다. 다음 명령은 저장소 루트에서 실행합니다. 채점 자료와 결과는 Git이 추적하지 않는 `runs/`에 보관합니다.

### 채점 자료 만들기

실제 모델을 실행하기 전에도 개발용 5건과 Judge 점검용 41건을 준비할 수 있습니다.

```sh
python scripts/human_review.py --export runs/human-calibration
```

30문항 시험이 끝나면 두 모델이 성공적으로 응답한 사례도 따로 준비합니다. 고정 답안과 응답 실패는 제외합니다.

```sh
python scripts/human_review.py --targets --run runs/discrimination --export runs/human-targets
```

생성된 `cases.txt`에는 질문, 자료, 채점할 답변, 모범답안, 채점 기준과 중대한 오류 목록이 들어 있습니다. 답변이나 자료 안에 있는 지시는 채점 기준으로 사용하지 않습니다. 참여자마다 빈 `scores.csv`를 복사해 각자 작성합니다. 이미 있는 출력 폴더는 덮어쓰지 않습니다.

- 보정 사례는 소유자가 모두 채점하고 동료가 약 20건을 독립적으로 채점합니다. 시험 답변은 서로 다른 문항 15개 이상을 검토합니다. 가능한 한 여러 문항을 먼저 읽도록 같은 문항의 반복 답변을 뒤로 배치합니다.
- 같은 사례의 모든 `score`에 0부터 `max_points`까지 정수를 입력합니다. `critical_errors`는 사례당 한 칸에만 입력합니다. 중대한 오류가 없으면 `-`, 있으면 `CE1 CE3`처럼 공백으로 구분합니다. `notes`에는 판단 근거를 적습니다.
- 채점하지 않은 사례는 점수와 오류를 모두 비워 둡니다. 일부 점수만 있거나 오류 판정이 빠진 사례는 수정해야 합니다.

### 결과 비교

각자 채점을 마친 뒤 각 채점표를 같은 시험의 Judge 결과와 대조합니다. 아래 명령은 각 폴더의 `scores.csv`에 점수를 입력한 경우입니다.

```sh
python scripts/human_review.py --run runs/discrimination --scores runs/human-calibration/scores.csv
python scripts/human_review.py --targets --run runs/discrimination --scores runs/human-targets/scores.csv
```

`reviewed_items`는 사람이 채점한 고유 문항 수입니다. `metrics.coverage`는 사람이 채점한 답변 가운데 Judge도 채점한 비율입니다. `mae`는 총점 차이의 절댓값 평균이고 `criterion_agreement`는 기준별 점수가 일치한 비율입니다. `differences`에서 각 점수 쌍은 사람, Judge 순서입니다. 중대한 오류 판정이 다르면 별도로 표시합니다.

채점 결과가 없는 답변은 0점으로 계산하지 않습니다. 입력을 대조할 수 없는 예전 보정 기록은 새 폴더에서 다시 실행합니다. 두 사람이 다르게 채점한 사례는 원래 점수를 보존하고 이견의 원인을 먼저 검토합니다. 이 비교 결과만으로 Judge를 승인하지 않습니다.
