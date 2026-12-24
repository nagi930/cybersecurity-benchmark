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

## 질문 중심 답안 작성 기준 (우선 적용)

이 절은 앞선 고정 구조 예시보다 우선한다. 첫 문단에서 질문의 핵심 결론 또는 정의를 직접 제시한다. 헤더는 필요한 경우에만 사용하며 '종합 판단', '기술적 원리', '판단 한계' 같은 일반적인 분류 대신 해당 문항의 기술적 쟁점을 나타낸다. EL1은 정확한 정의, EL2는 작동 원리와 조건, EL3은 데이터 해석, EL4는 근거 기반 판단, EL5는 통합 분석과 필요한 대응을 중심으로 한다. 질문에 없는 대응 절차나 형식적 경쟁 가설을 강제하지 않는다. 관측 사실을 반복하기보다 증거가 결론을 지지하는 이유와 판정을 바꿀 증거를 설명한다. Markdown 표와 ASCII 도식은 실제 reference_answer 문자열에 저장하되 본문과 불필요하게 중복하지 않는다. 도식이나 분량 자체는 채점하지 않는다. 배점은 핵심 역량과 오류의 중요도에 비례하도록 설계하며 결론과 근거를 구분한다. 기존 calibration과 연결된 배점을 바꾸면 기대 점수도 재검토한다. 중대한 오류는 별도 기록하고 일반 점수로 상쇄된 것으로 간주하지 않는다. 기존 37개 수정 문항은 이 기준으로 다시 검토하며 최종 승인은 원자료 및 채점 검증 후에만 가능하다.

## Question-led answer standard (supersedes fixed section templates)

- Begin with the direct answer to the actual question, including scope and decisive reason where relevant. No mandatory introductory heading or repeated conclusion.
- Use content-specific headings that communicate the technical issue, not generic labels such as judgment, principle, limitation or investigation. Short factual answers need no headings.
- Explain how evidence supports the conclusion; distinguish observations, inference, assumptions and policy. Compare plausible alternatives only when relevant, and explain what evidence would change the judgment.
- Use Markdown tables and fenced text diagrams only when they add clarity. Store them directly in reference_answer. Do not require candidates to reproduce formatting.
- Tailor depth to the question and evaluation level. Do not add unrelated incident response or arbitrary length requirements.
- Allocate criterion points according to substantive importance, with explicit partial-credit conditions. Separate critical errors from raw score; a correct unsupported conclusion must not earn all reasoning points. Recalibrate any changed rubric before approval.
- Review question, scenario, answer, rubric and evidence together. Check each example against the actual scenario, each criterion's partial-credit sum against its maximum, and all added technical claims against sources before approval. Draft revision is not source verification.

## 문체와 판단 기준 (모든 답안에 적용)

- 첫 문장에서 질문에 바로 답한다. 이어서 결론을 정한 증거와 그 이유를 쓴다.
- 확인된 사실, 추론, 가정을 섞지 않는다. 증거가 충분하면 단정하고, 부족하면 말할 수 있는 범위와 결론을 바꿀 증거를 밝힌다.
- 원인을 물으면 유력한 설명을 다른 주요 설명과 비교한다. 형식을 맞추려고 약한 설명을 나열하지 않는다.
- 조사와 대응은 결론을 가장 크게 바꾸는 것부터 쓰고, 결과에 따라 무엇이 달라지는지 적는다.
- 표본에서 얻은 수치는 오차 범위를 함께 쓴다. 시나리오의 날짜, 보관 기간, 건수로 실제로 가능한 조치인지 확인한다.
- 익숙한 말로 쓰고 필요한 전문 용어는 짧게 풀이한다. 보고서 투의 추상적인 표현을 피한다.
- 단어를 가운뎃점으로 잇지 않는다. 와/과, 및, 쉼표, 빗금을 쓴다.
- "결론", "근거", "한계"처럼 어느 문항에나 붙일 수 있는 제목을 쓰지 않는다.

가운뎃점과 일반적인 제목은 `quality_checks.py`가 검사한다. 나머지는 검토자가 확인한다.

## 문체와 깊이 (전문가 수준)

- 모든 모범답안은 합니다체로 쓴다. 자동 검사가 평서형 어미를 찾는다. 인용문 안의 말은 예외다.
- 답은 그 분야 실무자가 읽어도 새로 얻을 것이 있어야 한다. 채점 요소를 채운 뒤 다음 중 문항에 맞는 것을 더한다: 동작 원리와 표준의 규정, 제품 필드의 정확한 의미, 결론을 가르는 구체적인 기록이나 시험, 계산으로 확인한 범위, 흔한 수정안이 실패하는 경우.
- 관련 없는 지식을 나열하지 않는다. EL1 문항은 짧게 유지한다.
- 추가한 전문 내용은 채점 기준이 요구하지 않는 한 채점하지 않는다. 필수 요소로 삼으려면 문항과 채점 기준을 함께 바꾼다. EL4와 EL5는 질문이 요구한 전문가 분석을 마지막 항목에서 채점한다.
