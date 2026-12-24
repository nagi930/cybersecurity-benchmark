# Target runner contract

Baseline requests are constructed from an explicit allowlist: question and scenario only, plus a versioned system instruction. IDs, competency labels, answer, rubric and evidence are not serialized into model messages. Scenario text is untrusted; prompt instructions alone cannot guarantee injection resistance.

The runner must retain raw responses and distinguish transport errors, truncation and empty final answers from scored responses. Target and Judge execute independently. Record model, request parameters, dataset and prompt hashes, attempt and repetition IDs, latency and token usage when available. Never persist API keys. Resume must verify experiment identity before skipping completed items.

Implemented: message construction, sequential API execution, append-only responses, repeats, and resume with an identity check.

Known gaps:

- No retry on transport errors, no concurrency, no context-length check.
- A torn last line in responses.jsonl prevents resume.
- Any config change, including timeout, or a different --limit changes the experiment identity.
- Truncated responses are requested again on every resume.
- The system instruction asks the model to separate facts from inference, which overlaps with scored criteria.
