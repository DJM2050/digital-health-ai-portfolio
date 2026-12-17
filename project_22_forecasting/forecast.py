"""Transparent time-series baselines with temporal holdout and uncertainty bands."""
from __future__ import annotations

import math
from collections import defaultdict
from typing import Any


MODEL_NAMES = ("last_value", "linear_trend", "seasonal_naive_12")


class ForecastError(ValueError):
    pass


def _linear_forecast(history: list[float]) -> float:
    n = len(history)
    if n < 2:
        return history[-1]
    x_mean = (n - 1) / 2
    y_mean = sum(history) / n
    denominator = sum((x - x_mean) ** 2 for x in range(n))
    slope = sum((x - x_mean) * (y - y_mean) for x, y in enumerate(history)) / denominator
    return y_mean + slope * (n - x_mean)


def predict_one(model: str, history: list[float]) -> float:
    if not history:
        raise ForecastError("forecast history cannot be empty")
    if model == "last_value":
        return history[-1]
    if model == "linear_trend":
        return _linear_forecast(history)
    if model == "seasonal_naive_12":
        return history[-12] if len(history) >= 12 else history[-1]
    raise ForecastError(f"unsupported model: {model}")


def mae(actual: list[float], predicted: list[float]) -> float:
    return sum(abs(a - p) for a, p in zip(actual, predicted)) / len(actual)


def rmse(actual: list[float], predicted: list[float]) -> float:
    return math.sqrt(sum((a - p) ** 2 for a, p in zip(actual, predicted)) / len(actual))


def smape(actual: list[float], predicted: list[float]) -> float:
    values = [2 * abs(a - p) / (abs(a) + abs(p)) for a, p in zip(actual, predicted) if abs(a) + abs(p) > 0]
    return (sum(values) / len(values) * 100) if values else 0.0


def _walk_forward(values: list[float], start: int, end: int, model: str) -> tuple[list[float], list[float]]:
    history = list(values[:start])
    predictions, actual = [], []
    for index in range(start, end):
        predictions.append(predict_one(model, history))
        actual.append(values[index])
        history.append(values[index])
    return actual, predictions


def _quantile(values: list[float], probability: float) -> float:
    ordered = sorted(values)
    if not ordered:
        return 0.0
    position = (len(ordered) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def evaluate_series(months: list[str], values: list[float]) -> dict[str, Any]:
    if len(months) != len(values) or len(values) < 18:
        raise ForecastError("at least 18 aligned monthly observations are required")
    if months != sorted(months) or len(set(months)) != len(months):
        raise ForecastError("months must be unique and in ascending order")
    if any(not math.isfinite(value) for value in values):
        raise ForecastError("values must be finite")
    train_end = 12
    validation_end = min(18, len(values) - 1)
    if validation_end <= train_end or len(values) - validation_end < 1:
        raise ForecastError("temporal train/validation/test split is not viable")

    validation = {}
    for model in MODEL_NAMES:
        actual, predicted = _walk_forward(values, train_end, validation_end, model)
        validation[model] = {"mae": round(mae(actual, predicted), 4),
                             "rmse": round(rmse(actual, predicted), 4),
                             "actual": actual, "predicted": predicted}
    selected = min(MODEL_NAMES, key=lambda name: (validation[name]["mae"], name))
    residuals = [a - p for a, p in zip(validation[selected]["actual"], validation[selected]["predicted"])]
    lower_error, upper_error = _quantile(residuals, 0.05), _quantile(residuals, 0.95)

    test = {}
    test_actual = None
    for model in MODEL_NAMES:
        actual, predicted = _walk_forward(values, validation_end, len(values), model)
        test[model] = {"mae": round(mae(actual, predicted), 4),
                       "rmse": round(rmse(actual, predicted), 4),
                       "smape_pct": round(smape(actual, predicted), 3),
                       "predictions": [round(value, 4) for value in predicted]}
        test_actual = actual
    chosen_predictions = test[selected]["predictions"]
    intervals = []
    for month, actual, prediction in zip(months[validation_end:], test_actual or [], chosen_predictions):
        lower, upper = prediction + lower_error, prediction + upper_error
        intervals.append({"month": month, "actual": round(actual, 4), "forecast": prediction,
                          "lower_90": round(lower, 4), "upper_90": round(upper, 4),
                          "covered": lower <= actual <= upper})
    return {
        "observation_count": len(values),
        "split": {"train_months": months[:train_end], "validation_months": months[train_end:validation_end],
                  "test_months": months[validation_end:]},
        "validation_comparison": {name: {"mae": validation[name]["mae"], "rmse": validation[name]["rmse"]}
                                  for name in MODEL_NAMES},
        "selected_model": selected,
        "test_comparison": test,
        "prediction_intervals": intervals,
        "interval_coverage": round(sum(item["covered"] for item in intervals) / len(intervals), 4),
        "interval_mean_width": round(sum(item["upper_90"] - item["lower_90"] for item in intervals) / len(intervals), 4)
    }


def evaluate_dataset(curated_rows: list[dict[str, Any]]) -> dict[str, Any]:
    groups: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in curated_rows:
        groups[(str(row["region"]), str(row["indicator"]))].append(row)
    series_results = []
    for (region, indicator), rows in sorted(groups.items()):
        ordered = sorted(rows, key=lambda row: row["month"])
        result = evaluate_series([row["month"] for row in ordered],
                                 [float(row["mean_reported_value"]) for row in ordered])
        series_results.append({"region": region, "indicator": indicator, **result})

    region_metrics: dict[str, list[float]] = defaultdict(list)
    indicator_metrics: dict[str, list[float]] = defaultdict(list)
    for item in series_results:
        selected_mae = item["test_comparison"][item["selected_model"]]["mae"]
        region_metrics[item["region"]].append(selected_mae)
        indicator_metrics[item["indicator"]].append(selected_mae)
    return {
        "project": "22",
        "name": "Public-Health Forecasting & Model Comparison Lab",
        "data_mode": "synthetic-only",
        "series_count": len(series_results),
        "model_candidates": list(MODEL_NAMES),
        "selection_policy": "lowest validation MAE; deterministic tie-break by model name",
        "evaluation_method": "walk-forward one-step forecasts; chronological train/validation/test split",
        "series": series_results,
        "subgroup_diagnostics": {
            "by_region": {key: {"series_count": len(values), "mean_selected_test_mae": round(sum(values)/len(values), 4)}
                          for key, values in sorted(region_metrics.items())},
            "by_indicator": {key: {"series_count": len(values), "mean_selected_test_mae": round(sum(values)/len(values), 4)}
                             for key, values in sorted(indicator_metrics.items())}
        },
        "limitations": [
            "synthetic aggregate data only; no patient-level data or clinical predictions",
            "three transparent statistical baselines only; no deep learning or causal inference",
            "six validation points provide weak empirical uncertainty calibration",
            "subgroup metrics are descriptive and do not establish fairness or statistical significance",
            "no official indicator definition, denominator approval or programme-owner validation"
        ]
    }
