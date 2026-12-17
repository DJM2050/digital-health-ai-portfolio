# Project 23 — Health Programme Indicator & Cohort Analytics

**Status:** Implemented — automated tests and API smoke check passed in [CI run 50050799820](https://github.com/DJM2050/digital-health-ai-portfolio/actions/runs/50050799820). **Data mode:** synthetic-only. **Data mode:** synthetic-only.

## Purpose
Governed calculation layer for explicit indicator definitions, cohort windows, numerator/denominator rules, disaggregation, small-cell suppression and reproducible scorecards. Complements Project 20 (quality/lineage), Project 21 (data pipeline), Project 22 (forecast evaluation) and Project 49 (programme scorecard).

## Implemented
- Versioned local indicator definition with numerator, denominator, unit, aggregation, cadence, owner, source fields and approval scope.
- Cohort inclusion by index date; follow-up success requires completion inside the configured follow-up window.
- Deduplication by synthetic person key and index date; invalid and out-of-period records are counted as exclusions.
- Ratio-of-sums aggregation, not the unweighted mean of facility percentages.
- Region/facility disaggregation and configurable small-cell suppression; suppressed numerator, denominator and value are withheld.
- Definition and input SHA-256 fingerprints, source provenance and reproducible JSON scorecard.
- FastAPI liveness, registry and scorecard endpoints.

## Run
python -m pytest -q project_23_indicator_analytics/tests
python -m project_23_indicator_analytics.benchmark
uvicorn project_23_indicator_analytics.api:app --reload

Endpoints: GET /health/live, GET /definitions, POST /scorecards.

## Governance and limitations
Definitions are synthetic examples. Their local approved flag means only that they are enabled for this portfolio demonstration; it does not imply Ministry of Health, Last Mile Health, donor, clinical, M&E or institutional approval. A real programme must approve owners, numerator/denominator definitions, source fields, reporting periods, disaggregation permissions, denominator provenance, version effective dates and sign-off.

Forecasts from Project 22 are not observed programme results. The cohort fixture is intentionally separate from Project 21 facility aggregates because aggregate rows cannot reconstruct person-level cohorts.

Synthetic records only; person_key is an artificial fixture key. Suppression threshold five is illustrative, not an approved privacy standard; complementary suppression, differencing and repeated-query risk are not implemented. No patient data, clinical recommendations, causal inference, impact claims, live DHIS2/eCHIS/OpenHIM/FHIR, identity provider, production authorization, encryption or distributed processing. The registry is code-defined, not an authenticated immutable approval workflow.
