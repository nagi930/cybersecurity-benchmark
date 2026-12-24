# Reference answer authoring standard (draft)

Reference answers must be complete, technically accurate, and proportional to the question. Do not reward verbosity or require a candidate to reproduce the reference's headings or wording unless output format is explicitly assessed.

- EL1: definition and essential facts.
- EL2: principle, mechanism, applicable conditions and exceptions.
- EL3: conclusion, observed evidence, interpretation and limitations.
- EL4: conclusion, technical rationale, competing explanations, evidence sufficiency and next steps.
- EL5: incident assessment, correlated evidence, scope and impact, prioritized response, verification and residual uncertainty.

For long answers, use Markdown headings inside reference_answer. Select relevant sections rather than mechanically including every heading. Distinguish observed facts, inference, and assessment policy. Where evidence supports a positive or negative conclusion, state it rather than defaulting to uncertainty.

Rubric criteria must map to substantive answer components and evidence IDs. Define criterion-specific full, partial and zero credit conditions; avoid double counting. Accept equivalent technically correct answers, including concise answers. Critical errors remain separately recorded.

Existing 33 pilot items require review under this standard before release. This is an authoring policy, not an implemented schema change or a completed review.

## Substantive depth requirement

For EL3–EL5, the reference must explain the mechanism connecting each relevant observation to its conclusion, not merely restate the observation. Include product-specific field semantics, applicable configuration/version assumptions, competing explanations supported by the case, evidence limitations, concrete correlation steps, and what additional evidence would change the conclusion when relevant. For EL5 include impact and prioritized response with verification conditions. Do not invent evidence, impose arbitrary length quotas, or require irrelevant sections. Distinguish mandatory scored content from explanatory enrichment. Every mandatory criterion must be asked for or reasonably implied by the question, and traceable to evidence. Review existing items for substantive depth before release; headings alone are not sufficient. Vendor-native excerpts must identify product and log type and preserve original field semantics. Keep provenance in dataset documentation rather than repeating it in question wording.
