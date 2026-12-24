# Validation guide

Install with `python -m pip install -e .`.

- `cyberbench-validate`: structural blueprint checks.
- `cyberbench-validate --release`: also rejects unapproved competencies.
- `cyberbench-validate-dataset --questions Q.jsonl --answers A.jsonl --evidence E.jsonl --sources S.jsonl`: JSON Schema and cross-record checks.
- Add `--release` to reject unapproved records and competencies.

The current dataset CLI does not yet validate inference scope across transitive premises, semantic duplication, or actual quotation accuracy. A structural pass is not release approval. Source references and recorded publication approval are checked; this does not independently establish legal rights.

CI run 51486769551 failed at an intermediate commit before the jsonschema dependency was registered; the subsequent run 51486779693 succeeded. This records observed run outcomes, not a log-confirmed root cause.
