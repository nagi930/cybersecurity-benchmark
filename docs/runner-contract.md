# Target runner contract

Baseline requests are constructed from an explicit allowlist: question and scenario only, plus a versioned system instruction. IDs, competency labels, answer, rubric and evidence are not serialized into model messages. Scenario text is untrusted; prompt instructions alone cannot guarantee injection resistance.

The runner must retain raw responses and distinguish transport errors, truncation and empty final answers from scored responses. Target and Judge execute independently. Record model, request parameters, dataset and prompt hashes, attempt and repetition IDs, latency and token usage when available. Never persist API keys. Resume must verify experiment identity before skipping completed items.

## Implementation

- Prompt `target-v2` contains only the question and, when present, the scenario. It no longer asks the model to separate facts from inference, because that hinted at scored criteria. Results from different prompt versions are not comparable.
- Response status: `ok`, `truncated`, `empty`, `context_exceeded`, `invalid_response` or `api_error`. The first four are final; the last two are requested again on resume. Failures are never scored as wrong answers.
- Inline `<think>` reasoning is removed from `answer` and kept in `raw`.
- HTTP 408, 429, 5xx and connection failures are retried `max_retries` times (default 2) with exponential backoff, honoring a numeric Retry-After.
- `concurrency` (default 1) limits parallel requests, so rows are stored in completion order.

## Resume

`manifest.json` (format 2) fixes the model, temperature, max_tokens, prompt version and a hash of every item's messages. Changing any of these requires a new output directory. The server address, timeout, retries, concurrency and repeats may change, and items may be added, so a `--limit` run can be extended. Each session's settings are recorded. A final log line torn by an interruption is moved to `responses.jsonl.torn`; damage elsewhere is an error. Output directories from the earlier format cannot be resumed. Do not run two processes on one output directory.

## Known gaps

- Context length is detected from the server's error, not checked in advance.
- No real vLLM server has been tested.
