# Project 43 — Public-Health Operations ML & MLOps Assurance

A reproducible, dependency-free machine-learning lifecycle demonstration using **synthetic facility logistics data**. It predicts a simulated 30-day supply-interruption risk for operational planning research—not patient risk, diagnosis, triage, treatment or clinical decisions.

## What it demonstrates

- Deterministic synthetic dataset generation and schema validation.
- Six operational features: stock days, replenishment lead time, consumption variability, reporting delay, monthly demand and facility distance.
- Logistic regression trained with standardized features and L2 regularization.
- Chronological 70/30 train/holdout split to reduce temporal leakage.
- ROC-AUC, average precision, precision, recall, F1, Brier score and confusion matrix.
- Region and facility-type subgroup diagnostics (recall and false-positive rate).
- Population Stability Index (PSI) feature drift monitoring.
- Versioned JSON model artifact, evaluation report and explicit human approval gate.
- Automated tests covering determinism, validation, training, metrics, drift and pipeline artifacts.

## Run

From repository root:

    python -m project_43_operational_mlops.pipeline --output-dir project_43_operational_mlops/output
    python -m pytest -q project_43_operational_mlops/tests

Outputs: model-artifact.json and evaluation-report.json.

## Governance and limitations

All rows, facilities, regions, labels and relationships are generated for this demonstration. The target is an artificial operational event, not a validated estimate of real stockout probability. The chronological split is a software evaluation design, not external validation. Metrics, subgroup gaps and PSI are descriptive diagnostics; no threshold is approved for operational use. There is no real DHIS2 feed, inventory system integration, live inference API, retraining scheduler, model registry, signed provenance, alerting or field deployment. The pipeline always emits HOLD_FOR_HUMAN_REVIEW and automated_release_authorization=false. Do not use real facility, staff or patient data.

## Vacancy relevance

Demonstrates hands-on ML engineering, public-health data science, temporal validation, explainability-ready coefficients, subgroup evaluation, reproducibility, software testing and responsible model governance. It complements professional evidence; it does not prove production deployment or clinical validation.
