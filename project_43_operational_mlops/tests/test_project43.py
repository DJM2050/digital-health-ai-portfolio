import json
import pytest
from project_43_operational_mlops.data import generate_dataset, validate_dataset
from project_43_operational_mlops.metrics import classification_metrics
from project_43_operational_mlops.monitoring import population_stability_index
from project_43_operational_mlops.model import LogisticRiskModel
from project_43_operational_mlops.pipeline import run

def test_dataset_is_deterministic_and_schema_valid():
    a=generate_dataset(400,7); b=generate_dataset(400,7)
    assert a==b
    validate_dataset(a)
    assert len(a)==400
    periods=[row["period"] for row in a]
    assert periods==sorted(periods)
    assert periods[-1] <= "2027-01-01"

def test_dataset_rejects_duplicate_ids():
    rows=generate_dataset(300); rows[1]["record_id"]=rows[0]["record_id"]
    with pytest.raises(ValueError): validate_dataset(rows)

def test_logistic_model_trains_and_predicts_probabilities():
    rows=generate_dataset(400)
    model=LogisticRiskModel(epochs=200).fit(rows[:300])
    probs=model.predict_proba(rows[300:])
    assert len(probs)==100 and all(0<=p<=1 for p in probs)
    assert model.to_dict()["features"]

def test_metrics_known_case():
    m=classification_metrics([0,0,1,1],[0.1,0.4,0.6,0.9])
    assert m["accuracy"]==1.0 and m["roc_auc"]==1.0 and m["brier_score"]==pytest.approx(0.085)

def test_psi_detects_shift():
    reference=list(range(100)); current=list(range(100,200))
    assert population_stability_index(reference,current)>0.25

def test_pipeline_writes_human_gated_artifacts(tmp_path):
    report=run(str(tmp_path),400)
    artifact=json.loads((tmp_path/"model-artifact.json").read_text())
    assert report["dataset"]["synthetic"] is True
    assert report["governance"]["automated_release_authorization"] is False
    assert artifact["clinical_use"] is False
    assert (tmp_path/"evaluation-report.json").exists()
