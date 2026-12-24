# Target runner contract

Baseline requests are constructed from an explicit allowlist: question and scenario only, plus a versioned system instruction. IDs, competency labels, answer, rubric and evidence are not serialized into model messages. Scenario text is untrusted; prompt instructions alone cannot guarantee injection resistance.

The runner must retain raw responses and distinguish transport errors, truncation and empty final answers from scored responses. Target and Judge execute independently. Record model, request parameters, dataset and prompt hashes, attempt and repetition IDs, latency and token usage when available. Never persist API keys. Resume must verify experiment identity before skipping completed items.

The current implementation covers only message construction; API execution and persistence are not yet implemented.
