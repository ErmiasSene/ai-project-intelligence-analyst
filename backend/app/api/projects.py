import json
from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.database.models import Project
from app.analytics.financial import (
    calculate_project_financials, aggregate_costs_by_category, calculate_task_progress,
)
from app.analytics.risk import compute_risk_score
from app.ai.groq_client import chat_completion
from app.ai.prompts import SYSTEM_PROMPT, PROJECT_ANALYSIS_PROMPT

router = APIRouter(prefix="/projects", tags=["projects"])


class ProjectOut(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    budget: float
    revenue: float
    status: str
    start_date: Optional[date] = None  # ✅ Changed from str to date
    end_date: Optional[date] = None    # ✅ Changed from str to date

    model_config = ConfigDict(from_attributes=True)


@router.get("/", response_model=List[ProjectOut])
def list_projects(status: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(Project)
    if status:
        q = q.filter(Project.status == status)
    return q.all()


@router.get("/{project_id}")
def get_project(project_id: int, db: Session = Depends(get_db)):
    p = db.query(Project).filter(Project.id == project_id).first()
    if not p:
        raise HTTPException(404, "Project not found")
    return {
        "id": p.id, 
        "name": p.name, 
        "description": p.description,
        "budget": float(p.budget), 
        "revenue": float(p.revenue),
        "status": p.status, 
        "start_date": str(p.start_date) if p.start_date else None, 
        "end_date": str(p.end_date) if p.end_date else None,
    }


@router.get("/{project_id}/financials")
def project_financials(project_id: int, db: Session = Depends(get_db)):
    p = db.query(Project).filter(Project.id == project_id).first()
    if not p:
        raise HTTPException(404, "Project not found")
    
    current_cost = float(sum(c.amount for c in p.costs))
    tasks = [{"status": t.status, "completion_pct": float(t.completion_pct)} for t in p.tasks]
    progress = calculate_task_progress(tasks)
    completion = progress["avg_completion"] if progress["total"] else 0.0
    
    financials = calculate_project_financials(
        revenue=float(p.revenue), 
        budget=float(p.budget), 
        current_cost=current_cost, 
        completion_percentage=completion
    )
    
    return {
        "project_id": p.id, 
        "project_name": p.name,
        "current_cost": round(current_cost, 2), 
        "completion_pct": completion,
        **financials,
        "costs_by_category": aggregate_costs_by_category(
            [{"category": c.category, "amount": float(c.amount)} for c in p.costs]
        ),
    }


def _json_dumps(obj) -> str:
    return json.dumps(obj, default=str, indent=2)


@router.post("/{project_id}/ai-analysis")
def ai_analyze_project(project_id: int, db: Session = Depends(get_db)):
    """Full AI analysis: deterministic metrics → LLM interpretation."""
    p = db.query(Project).filter(Project.id == project_id).first()
    if not p:
        raise HTTPException(404, "Project not found")

    current_cost = float(sum(c.amount for c in p.costs))
    tasks_raw = [{"status": t.status, "completion_pct": float(t.completion_pct), "name": t.name} for t in p.tasks]
    progress = calculate_task_progress(tasks_raw)
    completion = progress["avg_completion"] if progress["total"] else 0.0
    
    financials = calculate_project_financials(
        revenue=float(p.revenue), 
        budget=float(p.budget), 
        current_cost=current_cost, 
        completion_percentage=completion
    )
    schedule = {"on_track": completion >= 50}
    risk = compute_risk_score(financials, schedule, progress)

    project_data = {
        "id": p.id, "name": p.name, "description": p.description,
        "budget": float(p.budget), "revenue": float(p.revenue),
        "start_date": str(p.start_date) if p.start_date else None, 
        "end_date": str(p.end_date) if p.end_date else None,
        "status": p.status,
    }

    prompt = PROJECT_ANALYSIS_PROMPT.format(
        project_data=_json_dumps(project_data),
        financials=_json_dumps({**financials, "current_cost": current_cost, "completion_pct": completion}),
        tasks=_json_dumps(progress),
        resources="N/A (extend with timesheet aggregation)",
        risk=_json_dumps(risk),
    )

    resp = chat_completion(
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2, max_tokens=1500,
    )

    return {
        "project": project_data,
        "financials": {**financials, "current_cost": current_cost, "completion_pct": completion},
        "risk": risk,
        "analysis": resp["content"],
    }