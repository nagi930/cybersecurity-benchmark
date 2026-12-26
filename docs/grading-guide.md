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

## Permitted scores

The `judge-v3` prompt supplies `allowed_scores` for each criterion. For a rubric with separate 3-point and 2-point elements, only 0, 2, 3 and 5 are valid. A separately stated alternative award is a standalone total. It cannot be added to another element. A legacy criterion without an explicit breakdown retains the integer range from zero to its maximum.

Grade validation and calibration use the same calculation. An unsupported value is a grading error. Keep the raw output and regrade in a new directory when changing the prompt or rubric. A valid total still needs a reason supported by the response and evidence.

## Report

```sh
cyberbench report --questions dataset/questions.jsonl \
  --responses runs/baseline/responses.jsonl \
  --grades runs/baseline/judge/grades.jsonl --output runs/baseline/report
```

Writes `report.json` and `report.md`: item and competency means, scores by level and topic, completion and grading rates, critical error rate, repeat consistency, latency and tokens. Means cover graded responses only; the floor counts every missing grade as zero. Pass the same questions that were run, because questions without a response count as `not_run`.

## Compare

`cyberbench compare --run NAME=DIR ...` reads several graded runs and writes `summary.md`, `summary.json` and `review.md`. The review file lists criteria that behaved unexpectedly, such as a reference answer that lost points, with the Judge's reasons. Runs named `hedge`, `assert`, `reference` and `swapped` are treated as controls made by `cyberbench control`; the first two other names are compared as strong and weak. See [the pilot test](discrimination-test.md).
