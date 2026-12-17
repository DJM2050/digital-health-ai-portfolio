"""Rule-based data quality and lineage observability over Project 38 ETL outputs."""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from typing import Any

RULES = [
    {"rule_id":"DQ-COMP-001","version":"1.0.0","dimension":"completeness","severity":"high","description":"Required source fields should be populated for every input row.","threshold":1.0,"owner":"data-steward"},
    {"rule_id":"DQ-VAL-001","version":"1.0.0","dimension":"validity","severity":"high","description":"At least 95% of input rows should be accepted by the upstream ETL validator.","threshold":0.95,"owner":"data-engineering"},
    {"rule_id":"DQ-UNQ-001","version":"1.0.0","dimension":"uniqueness","severity":"medium","description":"The upstream ETL duplicate-key count should be zero.","threshold":0,"owner":"data-steward"},
    {"rule_id":"DQ-TIME-001","version":"1.0.0","dimension":"timeliness","severity":"medium","description":"The batch maximum reporting delay should not exceed the illustrative seven-day threshold.","threshold":7,"owner":"programme-data-owner"},
    {"rule_id":"DQ-LIN-001","version":"1.0.0","dimension":"lineage","severity":"high","description":"Every required source field should have a registered transformation lineage event.","threshold":1.0,"owner":"data-engineering"},
    {"rule_id":"DQ-ANOM-001","version":"1.0.0","dimension":"validity","severity":"medium","description":"Rejected-row ratio should not exceed the illustrative five-percent batch threshold.","threshold":0.05,"owner":"data-quality-lead"},
]
REQUIRED_FIELDS = ("month", "region", "facility_id", "indicator", "reported_value", "target_value", "completeness_pct", "reporting_delay_days")


def default_lineage(run_id: str = "p20-demo-run") -> list[dict[str, str]]:
    return [{"source_dataset":"project38.synthetic_indicators","source_field":field,"transformation":"validated_and_loaded_by_project38_etl","target_dataset":"project38.indicator_observation","target_field":field,"run_id":run_id,"transformation_version":"1.0.0"} for field in REQUIRED_FIELDS]


class ObservatoryError(ValueError):
    pass


class DataQualityObservatory:
    def __init__(self) -> None:
        self.findings: dict[str, dict[str, Any]] = {}
        self.assessments: dict[str, dict[str, Any]] = {}

    @staticmethod
    def _ratio(numerator: float, denominator: float) -> float:
        return round(numerator / denominator, 4) if denominator else 1.0

    def assess(self, rows: list[dict[str, Any]], etl_summary: dict[str, int], lineage_events: list[dict[str, str]], batch_id: str) -> dict[str, Any]:
        if not batch_id.strip():
            raise ObservatoryError("batch_id is required")
        if not isinstance(rows, list) or not rows:
            raise ObservatoryError("at least one source row is required")
        required_counts = {field: sum(1 for row in rows if row.get(field) not in (None, "")) for field in REQUIRED_FIELDS}
        field_completeness = {field: self._ratio(count, len(rows)) for field, count in required_counts.items()}
        completeness = min(field_completeness.values())
        input_count = int(etl_summary.get("input_rows", len(rows)))
        accepted = int(etl_summary.get("accepted_rows", 0))
        rejected = int(etl_summary.get("rejected_rows", 0))
        duplicates = int(etl_summary.get("duplicate_rows", 0))
        if min(input_count, accepted, rejected, duplicates) < 0 or accepted + rejected != input_count:
            raise ObservatoryError("ETL summary counts are inconsistent")
        validity = self._ratio(accepted, input_count)
        uniqueness = self._ratio(max(0, input_count - duplicates), input_count)
        delays = []
        for row in rows:
            try:
                delays.append(int(row["reporting_delay_days"]))
            except (KeyError, TypeError, ValueError):
                continue
        max_delay = max(delays, default=0)
        expected_fields = set(REQUIRED_FIELDS)
        mapped_fields = {event.get("source_field") for event in lineage_events if event.get("source_dataset") and event.get("target_dataset") and event.get("transformation") and event.get("run_id") and event.get("transformation_version")}
        lineage_coverage = self._ratio(len(expected_fields & mapped_fields), len(expected_fields))
        metrics = {"input_rows":input_count,"accepted_rows":accepted,"rejected_rows":rejected,"duplicate_rows":duplicates,"field_completeness":field_completeness,"completeness_score":completeness,"validity_score":validity,"uniqueness_score":uniqueness,"timeliness_score":self._ratio(sum(1 for delay in delays if delay <= 7), len(delays)),"maximum_reporting_delay_days":max_delay,"lineage_coverage_score":lineage_coverage,"average_reporting_delay_days":round(sum(delays)/len(delays), 2) if delays else None}
        checks = [
            ("DQ-COMP-001", completeness >= 1.0, completeness, 1.0),
            ("DQ-VAL-001", validity >= 0.95, validity, 0.95),
            ("DQ-UNQ-001", duplicates == 0, duplicates, 0),
            ("DQ-TIME-001", max_delay <= 7, max_delay, 7),
            ("DQ-LIN-001", lineage_coverage >= 1.0, lineage_coverage, 1.0),
            ("DQ-ANOM-001", self._ratio(rejected, input_count) <= 0.05, self._ratio(rejected, input_count), 0.05),
        ]
        findings=[]
        rule_index={rule["rule_id"]:rule for rule in RULES}
        for rule_id, passed, observed, threshold in checks:
            if not passed:
                rule=rule_index[rule_id]
                finding_id=f"{batch_id}:{rule_id}"
                finding={"finding_id":finding_id,"batch_id":batch_id,"rule_id":rule_id,"rule_version":rule["version"],"dimension":rule["dimension"],"severity":rule["severity"],"observed":observed,"threshold":threshold,"description":rule["description"],"status":"open","review_owner":rule["owner"],"review_note":None}
                self.findings[finding_id]=finding
                findings.append(deepcopy(finding))
        dimension_scores={"completeness":completeness,"validity":validity,"uniqueness":uniqueness,"timeliness":metrics["timeliness_score"],"lineage":lineage_coverage}
        report={"project":"20","name":"Health Data Quality & Lineage Observatory","batch_id":batch_id,"assessed_at":datetime.now(timezone.utc).isoformat(),"data_mode":"synthetic-only","rule_set_version":"1.0.0","metrics":metrics,"dimension_scores":dimension_scores,"findings":findings,"finding_count":len(findings),"lineage_events":len(lineage_events),"lineage_fields_covered":sorted(expected_fields & mapped_fields),"rules_evaluated":len(checks),"limitations":["observability layer consumes Project 38 ETL summary; it does not replace or repeat upstream row validation","thresholds are illustrative and require programme-owner approval","lineage is declared metadata, not runtime-proven distributed lineage","in-memory findings and reviews are not durable or identity-backed","synthetic aggregate data only; no live DHIS2/eCHIS connection"]}
        self.assessments[batch_id]=deepcopy(report)
        return report

    def list_findings(self, status: str | None = None) -> list[dict[str, Any]]:
        if status not in (None, "open", "reviewed", "accepted", "false_positive"):
            raise ObservatoryError("unsupported finding status")
        return [deepcopy(item) for item in self.findings.values() if status is None or item["status"] == status]

    def review_finding(self, finding_id: str, reviewer_id: str, decision: str, note: str) -> dict[str, Any]:
        if finding_id not in self.findings:
            raise ObservatoryError("finding not found")
        if not reviewer_id.strip() or not note.strip():
            raise ObservatoryError("reviewer_id and note are required")
        if decision not in ("reviewed", "accepted", "false_positive"):
            raise ObservatoryError("unsupported review decision")
        item=self.findings[finding_id]
        if item["status"] != "open":
            raise ObservatoryError("finding is already closed for review")
        item.update({"status":decision,"reviewer_id":reviewer_id,"review_note":note,"reviewed_at":datetime.now(timezone.utc).isoformat()})
        return deepcopy(item)
