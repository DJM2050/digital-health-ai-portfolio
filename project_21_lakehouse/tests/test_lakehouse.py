import json
import pytest

from project_38_public_health_analytics.generate_data import generate_rows
from project_21_lakehouse.pipeline import LakehouseError, PublicHealthLakehouse


def test_medallion_layers_and_manifest_checksums(tmp_path):
    lakehouse = PublicHealthLakehouse(tmp_path / "lakehouse")
    rows = generate_rows(12)
    manifest = lakehouse.ingest("batch-001", rows)
    assert manifest["layers"]["raw"]["row_count"] == len(rows)
    assert manifest["layers"]["validated"]["accepted_rows"] == len(rows)
    assert manifest["layers"]["curated"]["aggregate_row_count"] > 0
    assert manifest["layers"]["raw"]["sha256"]
    assert manifest["layers"]["validated"]["sha256"]
    assert (tmp_path / "lakehouse/raw/batch-001.jsonl").exists()
    assert (tmp_path / "lakehouse/validated/batch-001.sqlite").exists()
    assert (tmp_path / "lakehouse/curated/batch-001.csv").exists()
    assert (tmp_path / "lakehouse/curated/batch-001.json").exists()


def test_same_batch_replay_is_idempotent(tmp_path):
    lakehouse = PublicHealthLakehouse(tmp_path / "lakehouse")
    rows = generate_rows(12)
    first = lakehouse.ingest("replay-001", rows)
    second = lakehouse.ingest("replay-001", rows)
    assert first == second


def test_changed_payload_cannot_overwrite_existing_batch(tmp_path):
    lakehouse = PublicHealthLakehouse(tmp_path / "lakehouse")
    rows = generate_rows(12)
    lakehouse.ingest("immutable-001", rows)
    changed = [row.copy() for row in rows]
    changed[0]["reported_value"] = "99"
    with pytest.raises(LakehouseError, match="different source content"):
        lakehouse.ingest("immutable-001", changed)


def test_schema_contract_rejects_missing_and_extra_fields(tmp_path):
    lakehouse = PublicHealthLakehouse(tmp_path / "lakehouse")
    rows = generate_rows(12)
    del rows[0]["facility_id"]
    with pytest.raises(LakehouseError, match="violates contract"):
        lakehouse.ingest("bad-missing", rows)
    rows = generate_rows(12)
    rows[0]["unapproved_field"] = "unexpected"
    with pytest.raises(LakehouseError, match="violates contract"):
        lakehouse.ingest("bad-extra", rows)


def test_invalid_rows_are_quarantined_by_existing_project38_etl(tmp_path):
    lakehouse = PublicHealthLakehouse(tmp_path / "lakehouse")
    rows = generate_rows(12)
    rows[0]["reported_value"] = "not-numeric"
    manifest = lakehouse.ingest("quarantine-001", rows)
    assert manifest["layers"]["validated"]["rejected_rows"] == 1
    assert manifest["quality"]["invalid_rows"] == 1
    assert manifest["layers"]["curated"]["aggregate_row_count"] > 0


def test_invalid_batch_id_fails_closed(tmp_path):
    lakehouse = PublicHealthLakehouse(tmp_path / "lakehouse")
    with pytest.raises(LakehouseError, match="batch_id"):
        lakehouse.ingest("../escape", generate_rows(12))
