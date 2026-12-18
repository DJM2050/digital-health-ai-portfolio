# Project 58 — AI Model Serving, MLOps & Deployment Operations Lab

**Status: local artifact-integrity checks, readiness API, hardened container example and Kubernetes reference manifests implemented; no model-serving backend or GPU deployment claimed.**

## Implemented

- SHA-256 verification for local model artifacts with path-traversal protection.
- Deployment gate for artifact provenance, image scans, licence approval, access control, telemetry and rollback.
- Liveness and fail-closed readiness endpoints.
- Non-root/read-only container and Kubernetes reference manifests with resource limits and default-deny egress.

## Run

```bash
python -m pytest -q project_58_model_deploy_ops/tests
python -m project_58_model_deploy_ops.benchmark
docker build -f project_58_model_deploy_ops/Dockerfile -t health-ai-model-api:dev .
```

The example Kubernetes image is a placeholder. Replace it with an immutable, signed image digest and add a reviewed model volume/provider before deployment.

## Not implemented / release gates

No vLLM, TGI, Triton or ONNX Runtime inference execution; no GPU, throughput, autoscaling or multi-node serving benchmark. Backend selection depends on model architecture, runtime compatibility and available hardware. Add load tests, p50/p95 latency and throughput, GPU/CPU memory measures, model rollback, SBOM, vulnerability remediation and signed-artifact verification before claiming deployment readiness.
