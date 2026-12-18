# Project 58 — AI Model Serving, MLOps & Deployment Operations Lab

**Status: DESIGN BASELINE ADDED — implementation and validation pending.** This project is now registered in the portfolio. The repository does not yet claim model training, production deployment, clinical validation, government integration or research publication for this project.

## Objective

Model packaging, inference API, GPU/CPU profiles, serving adapters for vLLM/TGI/Triton/ONNX Runtime, container orchestration, observability and rollback.

## Proposed engineering stack

Docker, Kubernetes, FastAPI, ONNX Runtime; vLLM/TGI/Triton as optional compatible backends

## Implementation boundary

No GPU cluster or production model serving is claimed. Begin with a CPU-safe mock/ONNX-capable service contract; backend selection depends on model architecture and available hardware.

## Delivery increments

1. **Contract and governance:** define data schemas, provenance, consent/licensing, threat model, model/task boundaries and acceptance criteria.
2. **Baseline:** implement a deterministic, reproducible baseline using synthetic or explicitly licensed/consented material.
3. **Model or service experiment:** add the selected model/provider behind a replaceable adapter; record exact versions, hardware, configuration and artifacts.
4. **Evaluation:** execute frozen hold-out tests, regression and subgroup analysis; publish failures and limitations.
5. **Operationalization:** package, monitor, document rollback and complete security/privacy review before any deployment claim.

## Acceptance evidence

Reproducible image; model checksum; readiness/liveness; load and concurrency tests; p50/p95 throughput/latency; resource telemetry; autoscaling/rollback runbook; SBOM.

## Dependencies and integration

- Portfolio foundations: Projects 19, 25, 26, 27, 28, 29, 35, 39, 41, 43 and 44 where relevant.
- Digital-health workflow and interoperability: Projects 36, 37, 42 and 51 where relevant.
- Shared cross-project evaluation and governance: Projects 13, 20, 30, 31, 33 and 57.

## Evidence wording

Name only the serving backends actually executed. Kubernetes manifests alone do not prove a scaled deployment.

**Evidence class:** planned portfolio engineering work until implementation artifacts and tests are committed. All health-related examples must remain synthetic or appropriately licensed/consented. No diagnosis, triage, prescribing or autonomous care decisions are authorized by this demonstration.
