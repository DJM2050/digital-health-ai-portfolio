"""Build a reproducible temporal model-comparison report from Project 21 curated data."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from project_38_public_health_analytics.generate_data import generate_rows
from project_21_lakehouse.pipeline import PublicHealthLakehouse
from .forecast import evaluate_dataset


def build_report():
    with TemporaryDirectory() as directory:
        root = Path(directory) / "lakehouse"
        manifest = PublicHealthLakehouse(root).ingest("p22-synthetic-source", generate_rows(24))
        curated_path = Path(manifest["layers"]["curated"]["json_path"])
        curated = json.loads(curated_path.read_text(encoding="utf-8"))
    report = evaluate_dataset(curated)
    report["source"] = {"project": "21", "batch_id": manifest["batch_id"],
                        "raw_sha256": manifest["layers"]["raw"]["sha256"],
                        "curated_sha256": manifest["layers"]["curated"]["json_sha256"]}
    return report


def main():
    report = build_report()
    output = Path("project_22_forecasting/output")
    output.mkdir(parents=True, exist_ok=True)
    path = output / "forecast-model-comparison.json"
    path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    assert report["series_count"] == 12
    assert set(report["model_candidates"]) == {"last_value", "linear_trend", "seasonal_naive_12"}
    print(json.dumps({"output": str(path), "series_count": report["series_count"],
                      "models": report["model_candidates"],
                      "subgroups": len(report["subgroup_diagnostics"]["by_region"])}, indent=2))


if __name__ == "__main__":
    main()
