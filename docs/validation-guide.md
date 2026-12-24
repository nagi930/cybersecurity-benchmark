# Validation guide

Install with `python -m pip install -e .`.

- `cyberbench-validate`: structural blueprint checks.
- `cyberbench-validate --release`: also rejects unapproved competencies.
- `cyberbench-validate-dataset --questions Q.jsonl --answers A.jsonl --evidence E.jsonl --sources S.jsonl`: JSON Schema and cross-record checks.
- Add `--release` to reject unapproved records and competencies.

- Add `--known-issues dataset/pilot/known_issues.json` to track draft defects. New issues fail, and so do listed issues that have been resolved: remove those lines in the same change.

Always errors: partial credit that does not sum to the criterion's points, and shorthand such as `각 1점` (write each part as `항목 N점`, and a lower alternative score as `...하면 N점`). Release errors, tracked in drafts: placeholder evidence, inference evidence that repeats the reference answer, and criteria without explicit partial credit.

The current dataset CLI does not yet validate inference scope across transitive premises, semantic duplication, or actual quotation accuracy. A structural pass is not release approval. Source references and recorded publication approval are checked; this does not independently establish legal rights.

CI run 51486769551 failed at an intermediate commit before the jsonschema dependency was registered; the subsequent run 51486779693 succeeded. This records observed run outcomes, not a log-confirmed root cause.
