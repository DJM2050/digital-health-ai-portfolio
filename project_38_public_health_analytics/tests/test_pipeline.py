from project_38_public_health_analytics.generate_data import generate_rows
from project_38_public_health_analytics.pipeline import run_etl, monthly_regional_series, validate_row
from project_38_public_health_analytics.evaluate import evaluate_series, error_metrics, moving_average_forecast

def test_generator_is_deterministic_and_has_expected_volume():
    first = generate_rows()
    assert first == generate_rows()
    assert len(first) == 24 * 4 * 5 * 3

def test_validator_rejects_out_of_range_and_bad_month():
    row = generate_rows(12)[0].copy()
    row["reported_value"] = "140"
    row["month"] = "2026-99"
    errors = validate_row(row)
    assert "reported_value_out_of_range" in errors
    assert "invalid_month" in errors

def test_etl_rejects_invalid_and_duplicate_rows(tmp_path):
    row = generate_rows(12)[0]
    bad = row.copy()
    bad["completeness_pct"] = "not-a-number"
    result = run_etl([row, row.copy(), bad], tmp_path / "test.sqlite")
    assert result == {"input_rows": 3, "accepted_rows": 1, "rejected_rows": 2, "duplicate_rows": 2}

def test_aggregation_and_time_aware_evaluation(tmp_path):
    rows = generate_rows()
    db = tmp_path / "analytics.sqlite"
    run_etl(rows, db)
    series = monthly_regional_series(db)
    result = evaluate_series(series, holdout_months=6, window=3)
    assert result["series_evaluated"] == 12
    assert all(item["train_end"] < item["test_start"] for item in result["results"])
    assert all(item["metrics"]["n"] == 6 for item in result["results"])

def test_metric_and_moving_average_calculations():
    assert moving_average_forecast([1, 2, 3, 4], 3) == 3
    metrics = error_metrics([10, 20], [12, 18])
    assert metrics["mae"] == 2
    assert metrics["rmse"] == 2
    assert metrics["wape_pct"] == round(4 / 30 * 100, 4)


def test_etl_rebuilds_database_without_stale_rows(tmp_path):
    db = tmp_path / "repeat.sqlite"
    rows = generate_rows(12)
    first = run_etl(rows, db)
    second = run_etl(rows[:3], db)
    assert first["accepted_rows"] == 12 * 4 * 5 * 3
    assert second["accepted_rows"] == 3
    series = monthly_regional_series(db)
    assert sum(len(values) for values in series.values()) == 3
