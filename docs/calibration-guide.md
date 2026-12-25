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
