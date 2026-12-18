# Project 52 — Clinical LLM Adaptation & Preference-Evaluation Lab

**Status: executable experiment planning and guarded local SFT handoff implemented; no fine-tuning run claimed.** Synthetic fixtures only.

## Implemented

- Pinned experiment metadata for base model, revision, license, dataset manifest digest and language scope.
- SFT/DPO objective validation; DPO planning rejects missing permissioned preference pairs.
- LoRA experiment plan with stable specification digest.
- Training JSONL validation for source/target/language/permission fields.
- Optional local-only SFT handoff to Project 27's PEFT launcher; the base checkpoint must already exist locally and the caller must confirm license approval.
- CI tests and deterministic plan report.

## Run

```bash
python -m pytest -q project_52_clinical_llm_finetune/tests
python -m project_52_clinical_llm_finetune.benchmark
```

Optional training dependencies are documented in [requirements-training.txt](requirements-training.txt). The local trainer is not executed in CI:

```python
from project_52_clinical_llm_finetune.train_local import train_local_sft
train_local_sft("approved-sft.jsonl", "./local-base-model", "./adapter-output",
                model_license_approved=True)
```

## Not implemented / release gates

No model weights, clinical corpus, LoRA adapter, QLoRA run, DPO/RLHF run, or model-quality gain is published. The optional path is SFT only and inherits Project 27's architecture-specific PEFT constraints. DPO requires a separately reviewed preference-training implementation. Before any clinical use: verify model and dataset licences, data controller permissions, leakage-safe evaluation, model-card provenance, independent clinical review, subgroup evaluation, safety red-teaming and rollback.

**Evidence boundary:** an experiment plan and input gate are software evidence, not proof of clinical reasoning or model fine-tuning.
