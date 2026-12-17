"""Medallion-style synthetic data pipeline built on Project 38 validation."""
from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from project_38_public_health_analytics.pipeline import REQUIRED, run_etl, validate_row

CONTRACT_VERSION = "1.0.0"
CONTRACT_FIELDS = tuple(sorted(REQUIRED))
BATCH_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$")


class LakehouseError(ValueError):
    """Raised when a batch violates the lakehouse contract or lifecycle."""


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(content, encoding="utf-8", newline="")
    os.replace(temporary, path)


class PublicHealthLakehouse:
    """Local medallion pipeline with immutable batch identity and audit manifest."""

    def __init__(self, root: str | Path):
        self.root = Path(root)
        self.raw_dir = self.root / "raw"
        self.validated_dir = self.root / "validated"
        self.curated_dir = self.root / "curated"
        self.manifest_dir = self.root / "manifests"

    @staticmethod
    def _validate_contract(rows: list[dict[str, Any]]) -> None:
        if not rows:
            raise LakehouseError("batch must contain at least one row")
        for index, row in enumerate(rows, start=1):
            if not isinstance(row, dict):
                raise LakehouseError(f"row {index} must be an object")
            missing = set(CONTRACT_FIELDS) - set(row)
            extra = set(row) - set(CONTRACT_FIELDS)
            if missing or extra:
                raise LakehouseError(
                    f"row {index} violates contract {CONTRACT_VERSION}; "
                    f"missing={sorted(missing)} extra={sorted(extra)}"
                )

    def _read_curated(self, database: Path) -> list[dict[str, Any]]:
        with sqlite3.connect(database) as connection:
            rows = connection.execute("""
                SELECT month, region, indicator, COUNT(*) AS facility_count,
                       ROUND(AVG(reported_value), 4) AS mean_reported_value,
                       ROUND(AVG(target_value), 4) AS mean_target_value,
                       ROUND(AVG(completeness_pct), 4) AS mean_completeness_pct,
                       MAX(reporting_delay_days) AS maximum_reporting_delay_days
                FROM indicator_observation
                GROUP BY month, region, indicator
                ORDER BY month, region, indicator
            """).fetchall()
        keys = ("month", "region", "indicator", "facility_count",
                "mean_reported_value", "mean_target_value",
                "mean_completeness_pct", "maximum_reporting_delay_days")
        return [dict(zip(keys, row)) for row in rows]

    def ingest(self, batch_id: str, rows: list[dict[str, Any]]) -> dict[str, Any]:
        if not BATCH_PATTERN.fullmatch(batch_id or ""):
            raise LakehouseError("batch_id must be 1-80 safe filename characters")
        self._validate_contract(rows)

        raw_content = "".join(canonical_json(row) + "\n" for row in rows)
        raw_hash = hashlib.sha256(raw_content.encode("utf-8")).hexdigest()
        raw_path = self.raw_dir / f"{batch_id}.jsonl"
        database_path = self.validated_dir / f"{batch_id}.sqlite"
        curated_path = self.curated_dir / f"{batch_id}.json"
        csv_path = self.curated_dir / f"{batch_id}.csv"
        manifest_path = self.manifest_dir / f"{batch_id}.json"

        if manifest_path.exists():
            existing = json.loads(manifest_path.read_text(encoding="utf-8"))
            if existing["layers"]["raw"]["sha256"] != raw_hash:
                raise LakehouseError("batch_id already exists with different source content")
            return existing

        if raw_path.exists():
            if sha256_file(raw_path) != raw_hash:
                raise LakehouseError("raw batch path exists with different content")
        else:
            atomic_write(raw_path, raw_content)

        validation_errors = [validate_row(row) for row in rows]
        summary = run_etl(rows, database_path)
        curated = self._read_curated(database_path)
        curated_content = json.dumps(curated, indent=2, sort_keys=True) + "\n"
        atomic_write(curated_path, curated_content)

        csv_path.parent.mkdir(parents=True, exist_ok=True)
        temporary_csv = csv_path.with_suffix(".csv.tmp")
        with temporary_csv.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(curated[0]) if curated else [
                "month", "region", "indicator", "facility_count", "mean_reported_value",
                "mean_target_value", "mean_completeness_pct", "maximum_reporting_delay_days"
            ])
            writer.writeheader()
            writer.writerows(curated)
        os.replace(temporary_csv, csv_path)

        manifest = {
            "project": "21",
            "name": "Public-Health Data Lakehouse & ETL Pipeline",
            "batch_id": batch_id,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "data_mode": "synthetic-only",
            "contract": {"name": "public-health-indicator-observation", "version": CONTRACT_VERSION,
                         "fields": list(CONTRACT_FIELDS), "additional_properties": False},
            "layers": {
                "raw": {"path": str(raw_path), "format": "canonical-jsonl", "sha256": sha256_file(raw_path),
                        "row_count": len(rows)},
                "validated": {"path": str(database_path), "format": "sqlite", "sha256": sha256_file(database_path),
                              **summary},
                "curated": {"json_path": str(curated_path), "csv_path": str(csv_path),
                            "json_sha256": sha256_file(curated_path), "csv_sha256": sha256_file(csv_path),
                            "aggregate_row_count": len(curated)}
            },
            "quality": {"valid_rows": sum(1 for errors in validation_errors if not errors),
                        "invalid_rows": sum(1 for errors in validation_errors if errors),
                        "rejection_reasons": sorted({error for errors in validation_errors for error in errors})},
            "lineage": [
                {"source": "raw.batch", "source_fields": list(CONTRACT_FIELDS),
                 "transformation": "Project 38 validate_row and run_etl",
                 "target": "validated.indicator_observation", "version": "project38-existing"},
                {"source": "validated.indicator_observation",
                 "source_fields": ["month", "region", "indicator", "reported_value", "target_value",
                                   "completeness_pct", "reporting_delay_days"],
                 "transformation": "group by month, region, indicator; calculate facility count and means/max",
                 "target": "curated.monthly_regional_indicator", "version": "1.0.0"}
            ],
            "idempotency": {"key": batch_id, "source_sha256": raw_hash,
                            "same_payload_replay": "returns existing manifest",
                            "different_payload_replay": "rejected"},
            "limitations": [
                "local filesystem and SQLite reference implementation; not a distributed lakehouse",
                "raw batch files are append-once by batch ID but storage-level WORM/object-lock is not configured",
                "curated means are illustrative aggregates and do not define official programme indicators",
                "no live DHIS2, eCHIS, OpenHIM, cloud object store or production scheduler is connected",
                "synthetic aggregate data only; no patient-level data"
            ]
        }
        atomic_write(manifest_path, json.dumps(manifest, indent=2, sort_keys=True) + "\n")
        return manifest
