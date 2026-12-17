"""Generate deterministic Project 21 lakehouse demonstration evidence."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from project_38_public_health_analytics.generate_data import generate_rows
from .pipeline import PublicHealthLakehouse


def build_report():
    with TemporaryDirectory() as directory:
        lakehouse = PublicHealthLakehouse(Path(directory) / "lakehouse")
        manifest = lakehouse.ingest("p21-synthetic-demo-001", generate_rows(12))
        replay = lakehouse.ingest("p21-synthetic-demo-001", generate_rows(12))
        assert replay["layers"]["raw"]["sha256"] == manifest["layers"]["raw"]["sha256"]
        return manifest


def main():
    report = build_report()
    output = Path("project_21_lakehouse/output")
    output.mkdir(parents=True, exist_ok=True)
    destination = output / "lakehouse-manifest.json"
    destination.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    assert report["layers"]["raw"]["row_count"] > 0
    assert report["layers"]["validated"]["accepted_rows"] > 0
    assert report["layers"]["curated"]["aggregate_row_count"] > 0
    print(json.dumps({"manifest": str(destination), "raw_rows": report["layers"]["raw"]["row_count"],
                      "validated_rows": report["layers"]["validated"]["accepted_rows"],
                      "curated_rows": report["layers"]["curated"]["aggregate_row_count"]}, indent=2))


if __name__ == "__main__":
    main()
