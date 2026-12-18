import pytest
from project_52_clinical_llm_finetune.experiment import ExperimentSpec, build_lora_plan, validate_experiment

def good(**overrides):
    values=dict(experiment_id="exp-1",base_model="local-model",base_revision="commit-123",
      model_license="Apache-2.0",dataset_manifest_sha256="a"*64,languages=("am","om"),
      objective="sft",preference_pairs_available=False,dataset_permission="approved",
      evaluation_split_disjoint=True)
    values.update(overrides);return ExperimentSpec(**values)

def test_valid_plan_does_not_claim_training():
    plan=build_lora_plan(good())
    assert plan["adapter"]["method"]=="LoRA"
    assert plan["training_executed"] is False
    assert plan["clinical_validation"]=="not_performed"

def test_dpo_requires_permissioned_preference_pairs():
    assert any("preference pairs" in e for e in validate_experiment(good(objective="dpo")))

def test_unknown_license_and_leaky_split_are_rejected():
    errors=validate_experiment(good(model_license="unknown",evaluation_split_disjoint=False))
    assert any("license" in e for e in errors)
    assert any("disjoint" in e for e in errors)

def test_invalid_digest_is_rejected():
    with pytest.raises(ValueError): build_lora_plan(good(dataset_manifest_sha256="not-a-hash"))
