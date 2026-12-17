import pytest

from project_22_forecasting.forecast import ForecastError, evaluate_series, predict_one
from project_22_forecasting.benchmark import build_report


def test_baselines_are_deterministic_and_use_history_only():
    history = [10.0 + index for index in range(12)]
    assert predict_one("last_value", history) == 21.0
    assert predict_one("linear_trend", history) == pytest.approx(22.0)
    assert predict_one("seasonal_naive_12", history) == 10.0


def test_temporal_split_and_prediction_intervals():
    months = [f"2025-{index:02d}" for index in range(1, 13)] + [f"2026-{index:02d}" for index in range(1, 13)]
    values = [40 + index * 0.5 + (index % 3) for index in range(24)]
    result = evaluate_series(months, values)
    assert len(result["split"]["train_months"]) == 12
    assert len(result["split"]["validation_months"]) == 6
    assert len(result["split"]["test_months"]) == 6
    assert len(result["prediction_intervals"]) == 6
    assert result["selected_model"] in ("last_value", "linear_trend", "seasonal_naive_12")
    assert all(item["lower_90"] <= item["upper_90"] for item in result["prediction_intervals"])


def test_insufficient_or_unordered_series_fail_closed():
    with pytest.raises(ForecastError, match="18"):
        evaluate_series(["2025-01"], [12.0])
    with pytest.raises(ForecastError, match="ascending"):
        evaluate_series(["2025-02", "2025-01"] + [f"2025-{i:02d}" for i in range(3, 19)], list(range(18)))


def test_end_to_end_comparison_from_project21_curated_layer():
    report = build_report()
    assert report["series_count"] == 12
    assert len(report["subgroup_diagnostics"]["by_region"]) == 4
    assert len(report["subgroup_diagnostics"]["by_indicator"]) == 3
    assert report["source"]["project"] == "21"
