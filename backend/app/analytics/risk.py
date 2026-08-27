"""Deterministic risk scoring engine."""
from typing import Dict, Any, List


def compute_risk_score(financials: Dict[str, Any], schedule: Dict[str, Any], tasks: Dict[str, Any]) -> Dict[str, Any]:
    score = 0.0
    signals: List[str] = []

    budget_used = financials.get("budget_used_pct", 0)
    if budget_used > 90:
        score += 30; signals.append("Budget nearly exhausted (>90%)")
    elif budget_used > 75:
        score += 15; signals.append("Budget consumption high (>75%)")

    overrun = financials.get("estimated_overrun", 0)
    if overrun > 0:
        score += min(25, overrun / 10000)
        signals.append(f"Forecasted budget overrun: ${overrun:,.0f}")

    if schedule.get("on_track") is False:
        score += 20; signals.append("Schedule forecast indicates delay")

    blocked = tasks.get("blocked", 0)
    total = max(1, tasks.get("total", 1))
    if blocked > 0:
        score += min(15, (blocked / total) * 30)
        signals.append(f"{blocked} blocked task(s)")

    score = min(100.0, score)
    level = "LOW" if score < 30 else ("MEDIUM" if score < 60 else ("HIGH" if score < 80 else "CRITICAL"))

    return {"score": round(score, 1), "level": level, "signals": signals}