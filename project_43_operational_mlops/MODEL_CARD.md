# Model Card — Synthetic Facility Supply Interruption Demonstrator

## Intended purpose
A portfolio demonstration of a reproducible ML workflow for an artificial facility logistics scenario. It is not a clinical model and must not inform individual patient care.

## Target and inputs
Target: synthetic binary indicator for a simulated facility supply interruption within 30 days. Inputs: stock days, replenishment lead time, consumption coefficient of variation, reporting delay, monthly demand and facility distance. No personal or patient-level attributes are present.

## Data provenance
Generated deterministically in code with a fixed seed. All records and labels are synthetic. No real health facility or national health-system data were used.

## Evaluation
Chronological 70/30 split. Report includes ROC-AUC, average precision, precision, recall, F1, Brier score, confusion matrix, subgroup recall/false-positive rates and PSI drift diagnostics. Results are software-demo metrics, not evidence of external validity.

## Risks and limitations
Synthetic data can encode arbitrary relationships and produce misleadingly strong metrics. Subgroup checks are small-sample diagnostics, not a fairness certification. PSI thresholds are heuristics. Coefficients are not causal explanations. No independent public-health logistics expert review has occurred.

## Governance
Human review is mandatory. The pipeline never authorizes release. No production endpoint, automated decision, alert, procurement action or patient-care recommendation is implemented. Real deployment would require approved data governance, data-quality assessment, prospective validation, threshold selection with programme owners, subgroup impact review, security assessment, monitoring ownership, incident response and documented human sign-off.
