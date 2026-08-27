"""Deterministic financial calculations — kept OUTSIDE the LLM."""
from decimal import Decimal
from typing import Dict, Any, List


def _to_float(x) -> float:
    """Handle Decimal/float/int uniformly."""
    if x is None:
        return 0.0
    return float(x)


def calculate_project_financials(
    revenue: float, budget: float, current_cost: float, completion_percentage: float,
) -> Dict[str, Any]:
    revenue, budget, current_cost, completion_percentage = map(
        _to_float, [revenue, budget, current_cost, completion_percentage]
    )
    profit = revenue - current_cost
    margin = (profit / revenue * 100) if revenue > 0 else 0.0
    budget_used = (current_cost / budget * 100) if budget > 0 else 0.0

    if completion_percentage > 0:
        estimated_final_cost = current_cost / (completion_percentage / 100.0)
    else:
        estimated_final_cost = current_cost

    estimated_profit = revenue - estimated_final_cost
    estimated_overrun = max(0.0, estimated_final_cost - budget)
    variance = budget - current_cost

    return {
        "profit": round(profit, 2),
        "margin_pct": round(margin, 2),
        "budget_used_pct": round(budget_used, 2),
        "estimated_final_cost": round(estimated_final_cost, 2),
        "estimated_profit": round(estimated_profit, 2),
        "estimated_overrun": round(estimated_overrun, 2),
        "remaining_budget": round(variance, 2),
    }


def aggregate_costs_by_category(costs: List[Dict[str, Any]]) -> Dict[str, float]:
    totals: Dict[str, float] = {}
    for c in costs:
        cat = c.get("category", "other")
        totals[cat] = totals.get(cat, 0.0) + _to_float(c.get("amount", 0.0))
    return {k: round(v, 2) for k, v in totals.items()}


def calculate_task_progress(tasks: List[Dict[str, Any]]) -> Dict[str, Any]:
    if not tasks:
        return {"total": 0, "done": 0, "in_progress": 0, "blocked": 0, "todo": 0, "avg_completion": 0.0}
    total = len(tasks)
    done = sum(1 for t in tasks if t.get("status") == "DONE")
    in_progress = sum(1 for t in tasks if t.get("status") == "IN_PROGRESS")
    blocked = sum(1 for t in tasks if t.get("status") == "BLOCKED")
    todo = sum(1 for t in tasks if t.get("status") == "TODO")
    avg = sum(_to_float(t.get("completion_pct", 0.0)) for t in tasks) / total
    return {
        "total": total, "done": done, "in_progress": in_progress,
        "blocked": blocked, "todo": todo, "avg_completion": round(avg, 2),
    }


def calculate_resource_utilization(timesheets: List[Dict[str, Any]]) -> Dict[str, Any]:
    if not timesheets:
        return {"total_hours": 0.0, "avg_hours_per_entry": 0.0, "entries": 0}
    total = sum(_to_float(t.get("hours", 0.0)) for t in timesheets)
    return {
        "total_hours": round(total, 2),
        "avg_hours_per_entry": round(total / len(timesheets), 2),
        "entries": len(timesheets),
    }