"""Reproducible, permission-aware experiment specifications for clinical LLM adaptation."""
from __future__ import annotations
from dataclasses import asdict, dataclass
import hashlib
import re

_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_ALLOWED_OBJECTIVES = {"sft", "dpo"}
_ALLOWED_LANGUAGES = {"en", "am", "om", "ti"}

@dataclass(frozen=True)
class ExperimentSpec:
    experiment_id: str
    base_model: str
    base_revision: str
    model_license: str
    dataset_manifest_sha256: str
    languages: tuple[str, ...]
    objective: str = "sft"
    preference_pairs_available: bool = False
    dataset_permission: str = "unknown"
    evaluation_split_disjoint: bool = False

def validate_experiment(spec: ExperimentSpec) -> list[str]:
    errors = []
    for field_name in ("experiment_id", "base_model", "base_revision", "model_license"):
        if not getattr(spec, field_name).strip():
            errors.append(f"{field_name} is required and must be pinned")
    if spec.model_license.lower() in {"unknown", "none", "unlicensed", "review-required"}:
        errors.append("model license must be reviewed before use")
    if not _SHA256.fullmatch(spec.dataset_manifest_sha256):
        errors.append("dataset_manifest_sha256 must be a lowercase SHA-256 digest")
    if not spec.languages or not set(spec.languages).issubset(_ALLOWED_LANGUAGES):
        errors.append("languages must be selected from en, am, om, ti")
    if spec.objective not in _ALLOWED_OBJECTIVES:
        errors.append("objective must be sft or dpo")
    if spec.objective == "dpo" and not spec.preference_pairs_available:
        errors.append("DPO requires explicitly permissioned preference pairs")
    if spec.dataset_permission != "approved":
        errors.append("dataset permission is not approved")
    if not spec.evaluation_split_disjoint:
        errors.append("a disjoint, frozen evaluation split is required")
    return errors

def build_lora_plan(spec: ExperimentSpec) -> dict:
    errors = validate_experiment(spec)
    if errors:
        raise ValueError("; ".join(errors))
    canonical = repr(asdict(spec)).encode("utf-8")
    return {"experiment_id":spec.experiment_id,
        "experiment_spec_sha256":hashlib.sha256(canonical).hexdigest(),
        "base_model":spec.base_model,"base_revision":spec.base_revision,
        "model_license":spec.model_license,"dataset_manifest_sha256":spec.dataset_manifest_sha256,
        "languages":list(spec.languages),"objective":spec.objective,
        "adapter":{"method":"LoRA","rank":8,"alpha":16,"dropout":0.05},
        "training_executed":False,"clinical_validation":"not_performed",
        "release_gate":"requires_training_artifacts_and_independent_review"}
