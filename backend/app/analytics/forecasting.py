"""Statistical forecasting (deterministic) — LLM only explains the output."""
import math
from typing import List, Dict, Any


def linear_forecast(values: List[float], periods_ahead: int = 3) -> Dict[str, Any]:
    """Simple linear regression forecast."""
    n = len(values)
    if n < 2:
        return {"forecast": values * periods_ahead if values else [], "slope": 0.0, "confidence": "low"}

    x_mean = (n - 1) / 2.0
    y_mean = sum(values) / n
    num = sum((i - x_mean) * (values[i] - y_mean) for i in range(n))
    den = sum((i - x_mean) ** 2 for i in range(n))
    slope = num / den if den != 0 else 0.0
    intercept = y_mean - slope * x_mean

    forecast = [round(intercept + slope * (n + k), 2) for k in range(periods_ahead)]
    residuals = [values[i] - (intercept + slope * i) for i in range(n)]
    rmse = math.sqrt(sum(r ** 2 for r in residuals) / n) if n else 0.0
    confidence = "high" if rmse < y_mean * 0.1 else ("medium" if rmse < y_mean * 0.25 else "low")

    return {
        "forecast": forecast, "slope": round(slope, 4),
        "rmse": round(rmse, 2), "confidence": confidence,
    }


def forecast_project_completion(
    completion_pct: float, days_elapsed: int, total_duration_days: int,
) -> Dict[str, Any]:
    if days_elapsed <= 0 or completion_pct <= 0:
        return {"estimated_days_remaining": None, "on_track": None, "velocity_pct_per_day": 0.0}

    velocity = completion_pct / days_elapsed
    remaining_pct = 100.0 - completion_pct
    days_remaining = remaining_pct / velocity if velocity > 0 else None
    expected_total = 100.0 / velocity if velocity > 0 else None
    on_track = (expected_total is not None) and (expected_total <= total_duration_days * 1.05)

    return {
        "velocity_pct_per_day": round(velocity, 4),
        "estimated_days_remaining": round(days_remaining, 1) if days_remaining else None,
        "estimated_total_days": round(expected_total, 1) if expected_total else None,
        "on_track": on_track,
    }