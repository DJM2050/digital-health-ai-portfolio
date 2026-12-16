from __future__ import annotations

from collections import defaultdict
from typing import Any
from project_38_public_health_analytics.pipeline import validate_row


def build_scorecard(rows: list[dict[str, Any]], target_attainment_threshold: float = 0.90) -> dict[str, Any]:
    if not isinstance(rows, list) or len(rows) > 100000:
        raise ValueError("rows must be a list containing at most 100000 observations")
    if not 0 < target_attainment_threshold <= 1:
        raise ValueError("target_attainment_threshold must be between 0 and 1")
    accepted: list[dict[str, Any]] = []
    rejected = 0
    seen: set[tuple[str, str, str]] = set()
    for index, row in enumerate(rows):
        if not isinstance(row, dict) or validate_row(row):
            rejected += 1
            continue
        key = (row["month"], row["facility_id"], row["indicator"])
        if key in seen:
            rejected += 1
            continue
        seen.add(key)
        accepted.append({
            "month": row["month"], "region": row["region"], "facility_id": row["facility_id"],
            "indicator": row["indicator"], "value": float(row["reported_value"]),
            "target": float(row["target_value"]), "completeness": float(row["completeness_pct"]),
            "delay": int(row["reporting_delay_days"]),
        })
    by_indicator: dict[str, list[dict[str, Any]]] = defaultdict(list)
    by_region_indicator: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    by_facility_indicator: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for item in accepted:
        by_indicator[item["indicator"]].append(item)
        by_region_indicator[(item["region"], item["indicator"])].append(item)
        by_facility_indicator[(item["facility_id"], item["indicator"])].append(item)

    indicator_results = []
    for indicator, observations in sorted(by_indicator.items()):
        value = sum(x["value"] for x in observations) / len(observations)
        target = sum(x["target"] for x in observations) / len(observations)
        attainment = value / target if target else 0.0
        months = sorted({x["month"] for x in observations})
        monthly = []
        for month in months:
            values = [x["value"] for x in observations if x["month"] == month]
            monthly.append({"month": month, "mean_value": round(sum(values) / len(values), 2)})
        half = max(1, len(monthly) // 2)
        first_mean = sum(x["mean_value"] for x in monthly[:half]) / len(monthly[:half])
        last_mean = sum(x["mean_value"] for x in monthly[-half:]) / len(monthly[-half:])
        indicator_results.append({
            "indicator": indicator, "observation_count": len(observations),
            "mean_reported_value": round(value, 2), "mean_target_value": round(target, 2),
            "target_attainment_ratio": round(attainment, 4),
            "performance_band": "on_track" if attainment >= target_attainment_threshold else "below_threshold",
            "trend_change_percentage_points": round(last_mean - first_mean, 2),
            "monthly_series": monthly,
            "interpretation": "Descriptive aggregate trend; not evidence that a programme caused the observed change.",
        })

    regional_results = []
    for (region, indicator), observations in sorted(by_region_indicator.items()):
        value = sum(x["value"] for x in observations) / len(observations)
        target = sum(x["target"] for x in observations) / len(observations)
        completeness = sum(x["completeness"] for x in observations) / len(observations)
        delay = sum(x["delay"] for x in observations) / len(observations)
        regional_results.append({"region": region, "indicator": indicator,
            "mean_reported_value": round(value, 2), "mean_target_value": round(target, 2),
            "target_attainment_ratio": round(value / target, 4) if target else 0.0,
            "mean_reporting_completeness_pct": round(completeness, 2),
            "mean_reporting_delay_days": round(delay, 2), "observation_count": len(observations)})

    gap_results = []
    for indicator in sorted(by_indicator):
        regions = [x for x in regional_results if x["indicator"] == indicator]
        if regions:
            low = min(regions, key=lambda x: x["mean_reported_value"])
            high = max(regions, key=lambda x: x["mean_reported_value"])
            gap_results.append({"indicator": indicator, "highest_region": high["region"],
                "lowest_region": low["region"], "observed_region_range_percentage_points": round(high["mean_reported_value"] - low["mean_reported_value"], 2),
                "interpretation": "Descriptive regional variation only; population need, access barriers and equity cannot be inferred without denominators and contextual data."})

    facility_results = []
    for (facility, indicator), observations in sorted(by_facility_indicator.items()):
        values = [x["value"] for x in observations]
        facility_results.append({"facility_id": facility, "indicator": indicator,
            "mean_reported_value": round(sum(values) / len(values), 2), "observation_count": len(values)})

    completeness = sum(x["completeness"] for x in accepted) / len(accepted) if accepted else 0.0
    delay = sum(x["delay"] for x in accepted) / len(accepted) if accepted else 0.0
    return {
        "report_version": "1.0", "evidence_class": "synthetic_aggregate_programme_data",
        "input_observations": len(rows), "accepted_observations": len(accepted), "rejected_observations": rejected,
        "data_acceptance_rate": round(len(accepted) / len(rows), 4) if rows else 0.0,
        "reporting_quality": {"mean_completeness_pct": round(completeness, 2), "mean_reporting_delay_days": round(delay, 2)},
        "indicator_scorecard": indicator_results, "regional_performance": regional_results,
        "regional_variation": gap_results, "facility_performance": facility_results,
        "review_questions": ["Which regions or facilities require data-quality verification before performance interpretation?",
            "Are denominators, population need and service-access context available to interpret regional variation?",
            "What programme activities and external factors may explain changes, and what independent evidence supports them?"],
        "guardrails": ["Synthetic aggregate records only; no patient-level data.",
            "Regional differences are descriptive, not an equity or causal impact finding.",
            "Targets are demonstration parameters, not official Ministry or donor targets.",
            "Do not use these outputs for funding allocation, facility ranking or clinical decisions."],
    }
