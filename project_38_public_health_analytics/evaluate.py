"""Time-aware moving-average baseline and subgroup error analysis."""
from __future__ import annotations
import math
from typing import Iterable

def moving_average_forecast(values: list[float], window: int = 3) -> float:
    if window < 1 or len(values) < window:
        raise ValueError("Not enough history for the requested moving-average window.")
    return sum(values[-window:]) / window

def error_metrics(actual: Iterable[float], predicted: Iterable[float]) -> dict[str, float]:
    pairs = list(zip(actual, predicted))
    if not pairs:
        raise ValueError("At least one actual/predicted pair is required.")
    errors = [prediction - observation for observation, prediction in pairs]
    absolute = [abs(error) for error in errors]
    mae = sum(absolute) / len(absolute)
    rmse = math.sqrt(sum(error * error for error in errors) / len(errors))
    denominator = sum(abs(observation) for observation, _ in pairs)
    wape = (sum(absolute) / denominator * 100.0) if denominator else 0.0
    return {"n": len(pairs), "mae": round(mae, 4), "rmse": round(rmse, 4), "wape_pct": round(wape, 4)}

def evaluate_series(series: dict[tuple[str, str], list[tuple[str, float]]], holdout_months: int = 6, window: int = 3) -> dict:
    if holdout_months < 1:
        raise ValueError("holdout_months must be positive.")
    results = []
    for (region, indicator), observations in sorted(series.items()):
        observations = sorted(observations, key=lambda item: item[0])
        if len(observations) <= holdout_months or len(observations) - holdout_months < window:
            continue
        train = observations[:-holdout_months]
        test = observations[-holdout_months:]
        history = [value for _, value in train]
        actual, predicted = [], []
        for month, value in test:
            prediction = moving_average_forecast(history, window)
            actual.append(value)
            predicted.append(prediction)
            history.append(value)
        results.append({
            "region": region,
            "indicator": indicator,
            "train_start": train[0][0],
            "train_end": train[-1][0],
            "test_start": test[0][0],
            "test_end": test[-1][0],
            "metrics": error_metrics(actual, predicted),
        })
    return {
        "method": f"rolling_{window}_month_moving_average",
        "holdout_months": holdout_months,
        "series_evaluated": len(results),
        "results": results,
        "interpretation": "Synthetic aggregate-data baseline only; not a validated forecasting model or clinical decision system.",
    }
