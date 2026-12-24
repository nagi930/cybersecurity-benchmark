# Independent grading

Use a separate Judge model where possible. Install with pip install -e .

```sh
cyberbench grade --config configs/judge.example.json \
  --questions dataset/questions.jsonl --answers dataset/answers.jsonl \
  --evidence evidence/evidence.jsonl --sources evidence/sources.jsonl \
  --responses runs/baseline/responses.jsonl --output runs/baseline/judge
```

Paths are examples, not a released dataset. Release validation is the default; use --allow-draft only for pilot work. Grading is sequential and can resume with identical inputs. Target failures are not scored. Judge errors remain retryable. A valid JSON grade does not establish scoring accuracy. Calibration and real model testing are pending. Use a new output directory for a different Judge or changed responses.
