"""Reproducible training, temporal holdout, monitoring and model-card export."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from .data import generate_dataset, validate_dataset
from .model import LogisticRiskModel
from .metrics import classification_metrics, subgroup_metrics
from .monitoring import feature_drift_report

def run(output_dir: str="project_43_operational_mlops/output", n: int=1800) -> dict:
    rows=generate_dataset(n=n); validate_dataset(rows)
    split=int(len(rows)*0.70); train,test=rows[:split],rows[split:]
    model=LogisticRiskModel().fit(train)
    probs=model.predict_proba(test); y=[r["supply_interruption_within_30d"] for r in test]
    metrics=classification_metrics(y,probs)
    groups=subgroup_metrics(test,y,probs)
    drift=feature_drift_report(train,test)
    artifact={"schema_version":"1.0","model":model.to_dict(),"training_rows":len(train),"evaluation_rows":len(test),"temporal_split":"first 70% train; final 30% holdout","target":"synthetic facility supply interruption within 30 days","synthetic_only":True,"clinical_use":False}
    report={"project":"43","name":"Public-Health Operations ML & MLOps Assurance","dataset":{"rows":len(rows),"train_rows":len(train),"holdout_rows":len(test),"synthetic":True},"evaluation":metrics,"subgroup_checks":groups,"feature_drift":drift,"governance":{"human_review_required":True,"automated_release_authorization":False,"clinical_use_permitted":False,"decision":"HOLD_FOR_HUMAN_REVIEW","reason":"Synthetic demonstration; no real-world validation, operational calibration, accountable service owner or approval."}}
    out=Path(output_dir); out.mkdir(parents=True,exist_ok=True)
    (out/"model-artifact.json").write_text(json.dumps(artifact,indent=2)+"\n")
    (out/"evaluation-report.json").write_text(json.dumps(report,indent=2)+"\n")
    return report

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--output-dir",default="project_43_operational_mlops/output")
    parser.add_argument("--rows",type=int,default=1800)
    args=parser.parse_args()
    report=run(args.output_dir,args.rows)
    print(json.dumps({"evaluation":report["evaluation"],"governance":report["governance"],"output_dir":args.output_dir},indent=2))

if __name__=="__main__": main()
