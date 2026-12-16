"""Deterministic synthetic aggregate public-health indicator generator."""
from __future__ import annotations
import csv
from datetime import date
from pathlib import Path

REGIONS = {
    "North": ["N-FAC-01", "N-FAC-02", "N-FAC-03", "N-FAC-04", "N-FAC-05"],
    "South": ["S-FAC-01", "S-FAC-02", "S-FAC-03", "S-FAC-04", "S-FAC-05"],
    "East": ["E-FAC-01", "E-FAC-02", "E-FAC-03", "E-FAC-04", "E-FAC-05"],
    "West": ["W-FAC-01", "W-FAC-02", "W-FAC-03", "W-FAC-04", "W-FAC-05"],
}
INDICATORS = {
    "anc4_coverage_pct": 62.0,
    "penta3_coverage_pct": 71.0,
    "institutional_delivery_pct": 48.0,
}
FIELDS = [
    "month", "region", "facility_id", "indicator", "reported_value",
    "target_value", "completeness_pct", "reporting_delay_days",
]

def generate_rows(months: int = 24) -> list[dict[str, str]]:
    if months < 12:
        raise ValueError("At least 12 months are required for a time-aware evaluation.")
    rows: list[dict[str, str]] = []
    start_year, start_month = 2025, 1
    for offset in range(months):
        year = start_year + (start_month - 1 + offset) // 12
        month_num = (start_month - 1 + offset) % 12 + 1
        month = date(year, month_num, 1).isoformat()[:7]
        for region_index, (region, facilities) in enumerate(REGIONS.items()):
            for facility_index, facility in enumerate(facilities):
                for indicator_index, (indicator, base) in enumerate(INDICATORS.items()):
                    trend = offset * (0.28 + indicator_index * 0.04)
                    seasonal = 1.4 if month_num in (3, 4, 9, 10) else -0.5
                    facility_effect = (facility_index - 2) * 0.65
                    region_effect = (region_index - 1.5) * 0.9
                    deterministic_noise = ((offset * 7 + facility_index * 3 + region_index + indicator_index * 5) % 9 - 4) * 0.22
                    value = max(0.0, min(100.0, base + trend + seasonal + facility_effect + region_effect + deterministic_noise))
                    completeness = 88 + ((offset + facility_index * 2 + region_index) % 13)
                    delay = (offset + facility_index + region_index * 2) % 8
                    rows.append({
                        "month": month,
                        "region": region,
                        "facility_id": facility,
                        "indicator": indicator,
                        "reported_value": f"{value:.2f}",
                        "target_value": "90.00",
                        "completeness_pct": f"{float(completeness):.2f}",
                        "reporting_delay_days": str(delay),
                    })
    return rows

def write_csv(path: str | Path, rows: list[dict[str, str]]) -> Path:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    return destination
