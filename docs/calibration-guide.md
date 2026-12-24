# Judge calibration

```sh
cyberbench calibrate --config configs/judge.example.json \
  --questions dataset/pilot/questions.jsonl --answers dataset/pilot/answers.jsonl \
  --evidence dataset/pilot/evidence.jsonl --sources dataset/pilot/sources.jsonl \
  --calibration dataset/calibration/development.jsonl \
  --split development --output runs/calibration-dev
```

Development labels are provisional, not independently reviewed. For validation, supply a combined calibration file with disjoint development and validation families and approved records, and select --split validation. Release dataset checks apply. Use a fresh output directory for each run. Reports contain coverage, MAE, criterion agreement and critical-error precision/recall; undefined metrics are null. No approval threshold is implemented. Do not tune on the independent validation split. Repeated grading, injection-specific metrics and independent expert review remain pending.
