# Project 55 — Low-Latency Voice-to-Voice Health Interaction Lab

**Status: DESIGN BASELINE ADDED — implementation and validation pending.** This project is now registered in the portfolio. The repository does not yet claim model training, production deployment, clinical validation, government integration or research publication for this project.

## Objective

Streaming audio orchestration across ASR, bounded language service and TTS; interruption handling, buffering, quantization/inference profiles and degraded-network behavior.

## Proposed engineering stack

WebSocket/FastAPI, asyncio, ONNX Runtime, model adapters, Docker; vLLM only for compatible LLM serving

## Implementation boundary

No low-latency voice-to-voice system or measured latency reduction is claimed. Build a modular streaming harness with mock providers first; keep all outputs non-clinical and human-supervised.

## Delivery increments

1. **Contract and governance:** define data schemas, provenance, consent/licensing, threat model, model/task boundaries and acceptance criteria.
2. **Baseline:** implement a deterministic, reproducible baseline using synthetic or explicitly licensed/consented material.
3. **Model or service experiment:** add the selected model/provider behind a replaceable adapter; record exact versions, hardware, configuration and artifacts.
4. **Evaluation:** execute frozen hold-out tests, regression and subgroup analysis; publish failures and limitations.
5. **Operationalization:** package, monitor, document rollback and complete security/privacy review before any deployment claim.

## Acceptance evidence

Measure first-audio latency, end-to-end p50/p95, real-time factor, packet loss, interruption recovery, memory/CPU/GPU and network profiles; test safe fallback.

## Dependencies and integration

- Portfolio foundations: Projects 19, 25, 26, 27, 28, 29, 35, 39, 41, 43 and 44 where relevant.
- Digital-health workflow and interoperability: Projects 36, 37, 42 and 51 where relevant.
- Shared cross-project evaluation and governance: Projects 13, 20, 30, 31, 33 and 57.

## Evidence wording

Do not claim speculative decoding or quantization gains without a measured comparison on named hardware and model versions.

**Evidence class:** planned portfolio engineering work until implementation artifacts and tests are committed. All health-related examples must remain synthetic or appropriately licensed/consented. No diagnosis, triage, prescribing or autonomous care decisions are authorized by this demonstration.
