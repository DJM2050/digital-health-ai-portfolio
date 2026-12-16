"""Validation, ETL and aggregation for synthetic programme indicators."""
from __future__ import annotations
import csv
import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Iterable

REQUIRED = {
    "month", "region", "facility_id", "indicator", "reported_value",
    "target_value", "completeness_pct", "reporting_delay_days",
}

def validate_row(row: dict[str, str]) -> list[str]:
    errors: list[str] = []
    missing = REQUIRED - set(row)
    if missing:
        return [f"missing_fields:{','.join(sorted(missing))}"]
    try:
        datetime.strptime(row["month"], "%Y-%m")
    except (TypeError, ValueError):
        errors.append("invalid_month")
    for field in ("region", "facility_id", "indicator"):
        if not str(row.get(field, "")).strip():
            errors.append(f"empty_{field}")
    for field in ("reported_value", "target_value", "completeness_pct"):
        try:
            value = float(row[field])
            if not 0 <= value <= 100:
                errors.append(f"{field}_out_of_range")
        except (TypeError, ValueError):
            errors.append(f"{field}_not_numeric")
    try:
        delay = int(row["reporting_delay_days"])
        if delay < 0 or delay > 365:
            errors.append("reporting_delay_days_out_of_range")
    except (TypeError, ValueError):
        errors.append("reporting_delay_days_not_integer")
    return errors

def create_schema(connection: sqlite3.Connection) -> None:
    connection.execute("""
        CREATE TABLE IF NOT EXISTS indicator_observation (
            month TEXT NOT NULL,
            region TEXT NOT NULL,
            facility_id TEXT NOT NULL,
            indicator TEXT NOT NULL,
            reported_value REAL NOT NULL CHECK(reported_value BETWEEN 0 AND 100),
            target_value REAL NOT NULL CHECK(target_value BETWEEN 0 AND 100),
            completeness_pct REAL NOT NULL CHECK(completeness_pct BETWEEN 0 AND 100),
            reporting_delay_days INTEGER NOT NULL CHECK(reporting_delay_days BETWEEN 0 AND 365),
            PRIMARY KEY(month, facility_id, indicator)
        )
    """)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS rejected_observation (
            row_number INTEGER NOT NULL,
            errors_json TEXT NOT NULL,
            row_json TEXT NOT NULL
        )
    """)
    connection.commit()

def load_csv(path: str | Path) -> list[dict[str, str]]:
    with Path(path).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))

def run_etl(rows: Iterable[dict[str, str]], database_path: str | Path) -> dict[str, int]:
    destination = Path(database_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    accepted = rejected = duplicates = 0
    seen: set[tuple[str, str, str]] = set()
    with sqlite3.connect(destination) as connection:
        create_schema(connection)
        # Rebuild deterministically on each run; never append stale synthetic output.
        connection.execute("DELETE FROM indicator_observation")
        connection.execute("DELETE FROM rejected_observation")
        for row_number, row in enumerate(rows, start=2):
            errors = validate_row(row)
            key = (row.get("month", ""), row.get("facility_id", ""), row.get("indicator", ""))
            if key in seen:
                errors.append("duplicate_facility_month_indicator")
                duplicates += 1
            seen.add(key)
            if errors:
                rejected += 1
                connection.execute(
                    "INSERT INTO rejected_observation VALUES (?, ?, ?)",
                    (row_number, json.dumps(errors), json.dumps(row, sort_keys=True)),
                )
                continue
            connection.execute(
                """INSERT INTO indicator_observation VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (row["month"], row["region"], row["facility_id"], row["indicator"],
                 float(row["reported_value"]), float(row["target_value"]),
                 float(row["completeness_pct"]), int(row["reporting_delay_days"])),
            )
            accepted += 1
        connection.commit()
    return {"input_rows": accepted + rejected, "accepted_rows": accepted, "rejected_rows": rejected, "duplicate_rows": duplicates}

def monthly_regional_series(database_path: str | Path) -> dict[tuple[str, str], list[tuple[str, float]]]:
    with sqlite3.connect(database_path) as connection:
        records = connection.execute("""
            SELECT month, region, indicator, AVG(reported_value)
            FROM indicator_observation
            GROUP BY month, region, indicator
            ORDER BY month, region, indicator
        """).fetchall()
    result: dict[tuple[str, str], list[tuple[str, float]]] = {}
    for month, region, indicator, value in records:
        result.setdefault((region, indicator), []).append((month, float(value)))
    return result

def write_json(path: str | Path, payload: dict) -> Path:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return destination
