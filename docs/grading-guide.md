# Independent grading

Use a separate Judge model where possible. Install with pip install -e .

```sh
cyberbench grade --config configs/judge.example.json \
  --questions dataset/questions.jsonl --answers dataset/answers.jsonl \
  --evidence evidence/evidence.jsonl --sources evidence/sources.jsonl \
  --responses runs/baseline/responses.jsonl --output runs/baseline/judge
```

Paths are examples, not a released dataset. Release validation is the default; use --allow-draft only for pilot work.

Grading resumes in the same directory and picks up responses added since the last run. Changing the Judge, its settings, the rubric or an already graded response requires a new output directory. Target failures are not scored. Judge errors are retried on resume, and unusable Judge output is kept in `raw` with the reason in `error`.

The Judge returns critical errors by ID (CE1, CE2, ...); stored grades contain the listed text. JSON inside a code block or after `<think>` reasoning is accepted, but two different grade objects in one response are an error. Set `structured_output` to true to send a JSON Schema constraint, if the server supports it. A valid JSON grade does not establish scoring accuracy.

## Report

```sh
cyberbench report --questions dataset/questions.jsonl \
  --responses runs/baseline/responses.jsonl \
  --grades runs/baseline/judge/grades.jsonl --output runs/baseline/report
```

Writes `report.json` and `report.md`: item and competency means, scores by level and topic, completion and grading rates, critical error rate, repeat consistency, latency and tokens. Means cover graded responses only; the floor counts every missing grade as zero. Pass the same questions that were run, because questions without a response count as `not_run`. Comparison between runs is not implemented.
