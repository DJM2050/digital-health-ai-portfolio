# Project 52 — Clinical LLM Adaptation & Preference-Evaluation Lab

**Status: architecture-aware local SFT/LoRA and optional QLoRA trainer implemented; no training run claimed.** Synthetic fixtures only.

## Implemented

- Pinned experiment metadata for base model/revision, licence, dataset-manifest digest, language and objective.
- SFT/DPO plan validation; DPO requires separate permissioned preference pairs and qualified reviewer evidence.
- Optional local-only DPO trainer for decoder-only causal models; it validates separate train/validation manifests, rejects prompt leakage, checks preference rights/reviewer role, and supports LoRA or optional QLoRA.
- Clinical preference examples require a qualified clinical reviewer; language review alone cannot approve clinical preference labels.
- Training JSONL validation with explicit permission checks and separate train/validation files; identical source/target/language rows across splits are rejected.
- Architecture-aware local training for decoder-only causal LMs (Llama/Mistral/Qwen/Gemma families) and encoder-decoder models.
- LoRA target-module detection from the local model architecture, causal prompt-loss masking and target-token checks.
- Version-tolerant Transformers evaluation-strategy configuration and training-provenance JSON with dataset/config digests and licence reference.
- Optional 4-bit QLoRA path that requires CUDA and compatible bitsandbytes; no download behavior.
- Project27's older seq2seq launcher remains reusable for seq2seq workflows; Project52's new trainer avoids forcing decoder-only models through AutoModelForSeq2SeqLM.
- Project tests and synthetic experiment report.

## Run

```bash
python -m pytest -q project_52_clinical_llm_finetune/tests
python -m project_52_clinical_llm_finetune.benchmark
```

Optional dependencies are in [requirements-training.txt](requirements-training.txt). A real run needs a local, licence-approved model and separate permissioned train/validation JSONL files with `source`, `target`, `language`, and `source_permission=permitted`.

```python
from project_52_clinical_llm_finetune.train_local import train_local_sft
train_local_sft(
    train_path="approved-train.jsonl",
    validation_path="approved-validation.jsonl",
    model_dir="./local-base-model",
    output_dir="./adapter-output",
    model_license_approved=True,
    model_license_reference="model card URL or local licence approval record",
    use_qlora=False,
)
```

Set `use_qlora=True` only with a compatible CUDA device and approved bitsandbytes/Transformers build. Do not use QLoRA based on the mere presence of a GPU.

## Not implemented / release gates

No model weights, clinical corpus, LoRA/QLoRA adapter, DPO/RLHF run or model-quality gain is published. DPO is implemented as an optional local trainer but has not been executed; it is not online PPO/RLHF and does not use a reward model. The adapter module detector intentionally fails if model projection names are unsupported. Before clinical use: verify model and dataset licences, data-controller permissions, leakage-safe evaluation, model-card provenance, independent clinical review, subgroup evaluation, safety red-teaming and rollback.

**Evidence boundary:** a training implementation is not proof that training was executed or that the adapted model provides safe clinical reasoning.
