"""Deterministic synthetic operational-risk dataset; no patient-level data."""
from __future__ import annotations
import math, random
from datetime import date, timedelta

FEATURES = ("stock_days", "lead_time_days", "consumption_cv", "reporting_delay_days", "monthly_demand", "distance_km")
REGIONS = ("North", "South", "East", "West")
FACILITY_TYPES = ("Health Centre", "Health Post", "Primary Hospital")

def generate_dataset(n: int = 1800, seed: int = 43) -> list[dict]:
    if n < 300:
        raise ValueError("n must be at least 300 for temporal evaluation")
    rng = random.Random(seed)
    start = date(2024, 1, 1)
    rows = []
    for i in range(n):
        stock_days = max(0.0, min(90.0, rng.gauss(24, 13)))
        lead_time = max(1.0, min(60.0, rng.gauss(12, 7)))
        consumption_cv = max(0.05, min(2.5, rng.lognormvariate(-1.0, 0.55)))
        reporting_delay = max(0.0, min(45.0, rng.expovariate(1/5)))
        monthly_demand = max(5.0, min(600.0, rng.lognormvariate(4.1, 0.65)))
        distance = max(1.0, min(250.0, rng.lognormvariate(3.0, 0.85)))
        region = REGIONS[i % len(REGIONS)]
        facility_type = FACILITY_TYPES[(i // 3) % len(FACILITY_TYPES)]
        drift = 0.22 if i >= int(n * 0.75) else 0.0
        z = (1.65 - 0.075*stock_days + 0.055*lead_time + 1.05*consumption_cv
             + 0.045*reporting_delay + 0.002*monthly_demand + 0.006*distance + drift)
        probability = 1.0 / (1.0 + math.exp(-max(-8.0, min(8.0, z - 1.4))))
        label = 1 if rng.random() < probability else 0
        rows.append({
            "record_id": f"SYN-{i+1:05d}",
            "period": (start + timedelta(days=30*(i // max(1, n//36)))).isoformat(),
            "region": region,
            "facility_type": facility_type,
            "features": {k: round(v, 4) for k, v in zip(FEATURES, (stock_days, lead_time, consumption_cv, reporting_delay, monthly_demand, distance))},
            "supply_interruption_within_30d": label,
        })
    return rows

def validate_dataset(rows: list[dict]) -> None:
    if not rows:
        raise ValueError("dataset is empty")
    ids = [r["record_id"] for r in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate record_id")
    for row in rows:
        if set(row["features"]) != set(FEATURES):
            raise ValueError("feature schema mismatch")
        if row["supply_interruption_within_30d"] not in (0, 1):
            raise ValueError("target must be binary")
