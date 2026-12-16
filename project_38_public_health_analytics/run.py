"""Run the complete synthetic public-health analytics workflow."""
from __future__ import annotations
import argparse
from pathlib import Path
from .generate_data import generate_rows, write_csv
from .pipeline import run_etl, monthly_regional_series, write_json
from .evaluate import evaluate_series

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", default="project-38-public-health-analytics/output")
    args = parser.parse_args()
    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    rows = generate_rows()
    csv_path = write_csv(output / "synthetic_indicators.csv", rows)
    quality = run_etl(rows, output / "analytics.sqlite")
    write_json(output / "data_quality_report.json", quality)
    evaluation = evaluate_series(monthly_regional_series(output / "analytics.sqlite"))
    write_json(output / "forecast_evaluation.json", evaluation)
    print({"csv": str(csv_path), "quality": quality, "series_evaluated": evaluation["series_evaluated"]})

if __name__ == "__main__":
    main()
