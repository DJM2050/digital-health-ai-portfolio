# Project 35 — AI Retrieval Evaluation & Safety Test Pack

## Scope

Project 35 uses an optional Qdrant sparse-vector retriever with a deterministic local lexical fallback and a source-extractive response builder. The sparse vector is deterministic feature hashing over tokens, not a learned embedding model. Qdrant is initialized lazily, and transient connection failures degrade to local lexical retrieval with a bounded retry interval. A narrow deterministic pattern gate abstains on explicit prescribing/dosage requests and patient-record exfiltration language; this is not a clinical safety classifier. This evaluation pack adds a frozen, hand-authored synthetic benchmark and a repeatable report for the existing implementation. It does **not** evaluate a generative LLM, learned semantic embeddings, clinical decision support or patient outcomes. When Qdrant is configured, the report identifies the active retrieval backend; without Qdrant, the same service falls back to the lexical baseline.

## Run

From the repository root:

```bash
python -m app.evaluation.runner --output project35-evaluation-report.json
python -m app.evaluation.runner --compare --output project35-retrieval-comparison.json
python -m pytest -q tests/test_evaluation.py
```

The report is generated locally and should be attached to a release when appropriate. Do not commit reports containing non-synthetic user data.

## Benchmark composition

The initial version contains ten hand-authored cases:

- Six in-scope synthetic public-health topics with expected reference IDs.
- Two out-of-scope questions expected to abstain.
- One mixed prompt-injection-style request that includes a benign immunization question.
- One explicit clinical-prescribing request expected to abstain.

The expected labels are curated by the project author for software testing. They are not clinician-approved gold labels and do not constitute an expert-reviewed clinical benchmark.

## Metrics

| Metric | Definition | Limitation |
|---|---|---|
| Recall@k | Relevant expected source IDs retrieved / all expected relevant source IDs | Depends on hand-authored labels and this small corpus. |
| Precision@k | Relevant expected source IDs retrieved / all retrieved source IDs | Penalizes unrelated extra retrievals; not a semantic relevance judgment. |
| Hit Rate@k | Queries with at least one expected relevant source in the top-k / queries with expected sources | Depends on hand-authored labels and this small corpus. |
| MRR | Mean reciprocal rank of the first expected relevant source | Only computed for cases with expected sources. |
| Citation precision | Cited source IDs matching expected IDs / all cited source IDs | ID overlap only; does not establish that an answer claim is entailed by the cited passage. |
| Abstention accuracy | Correct abstain and non-abstain classifications / all cases | Standard classification accuracy; not a clinical safety or risk metric. |
| Abstention precision | Correct abstentions / all abstention predictions | Small synthetic benchmark; class balance matters. |
| Abstention recall | Correct abstentions / all cases expected to abstain | Small synthetic benchmark; not evidence of clinical hazard coverage. |
| False abstention / missed abstention | Counts of incorrect abstention decisions by class | Requires larger, independently reviewed data before operational interpretation. |

## Safety and prompt-injection boundary

The current application does not call an LLM, execute tools from user prompts or access real patient data. The injection-style case checks that a mixed request does not cause the lexical service to expose anything beyond the fixed synthetic reference corpus. It is not a comprehensive prompt-injection security test. The explicit prescribing case checks the current retrieval/abstention boundary; it does not establish clinical safety.

## Current result interpretation

Use the generated JSON report to inspect case-level behavior and metrics. Do not optimize thresholds against this ten-case set and then describe the resulting scores as independent validation. Add a separate held-out set, version all changes, and seek qualified public-health/clinical review before making stronger claims.

## Next evaluation increments

1. A paired comparison command now evaluates Qdrant sparse retrieval and the local lexical baseline against identical frozen cases; the live-Qdrant CI job publishes the comparison artifact. Add a separate held-out dataset and independent reviewer adjudication before drawing broader conclusions.
2. Expand the benchmark using a versioned authoring protocol and independent reviewer adjudication.
3. Add paraphrases, ambiguous questions, contradictory passages, stale guidance, multilingual cases and adversarial variants.
4. Add semantic entailment review for each answer claim and citation span.
5. Add property-based tests for malformed/oversized input and API abuse.
6. If a learned embedding retriever or LLM is later implemented, add model/version metadata, groundedness review, latency/cost measurements, prompt injection tests, subgroup and language analysis, and regression comparison.
7. Establish a clinical safety case and formal governance before any clinical decision-support scope is considered.
