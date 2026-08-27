"""Tool definitions and executor for the AI agent — MySQL-compatible."""
import json
import logging
from typing import Dict, Any, List, Callable

from sqlalchemy.orm import Session

from app.database.models import Project, ProjectCost, ProjectTask, Employee, Timesheet
from app.analytics.financial import (
    calculate_project_financials, aggregate_costs_by_category,
    calculate_task_progress, calculate_resource_utilization,
)
from app.analytics.risk import compute_risk_score

logger = logging.getLogger(__name__)


# ---------- Tool schemas (OpenAI function-calling format) ----------

TOOL_SCHEMAS: List[Dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "list_projects",
            "description": "List all projects with basic info. Use when the user asks about projects generally.",
            "parameters": {
                "type": "object",
                "properties": {
                    "status": {"type": "string", "description": "Optional filter: PLANNING, IN_PROGRESS, AT_RISK, COMPLETED, ON_HOLD"}
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_project",
            "description": "Get detailed info for a single project by ID or name.",
            "parameters": {
                "type": "object",
                "properties": {
                    "project_id": {"type": "integer"},
                    "name": {"type": "string"},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_project_financials",
            "description": "Return deterministic financial metrics for a project.",
            "parameters": {
                "type": "object",
                "properties": {"project_id": {"type": "integer"}},
                "required": ["project_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_project_costs",
            "description": "Return itemized costs for a project.",
            "parameters": {
                "type": "object",
                "properties": {"project_id": {"type": "integer"}},
                "required": ["project_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_project_tasks",
            "description": "Return tasks for a project.",
            "parameters": {
                "type": "object",
                "properties": {"project_id": {"type": "integer"}},
                "required": ["project_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_risk_assessment",
            "description": "Return a deterministic risk score and signals for a project.",
            "parameters": {
                "type": "object",
                "properties": {"project_id": {"type": "integer"}},
                "required": ["project_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_documents",
            "description": "Semantic search over uploaded company documents (contracts, specs, meeting notes).",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "top_k": {"type": "integer", "default": 4},
                },
                "required": ["query"],
            },
        },
    },
]


# ---------- Tool implementations ----------

def _resolve_project(db: Session, project_id: int = None, name: str = None) -> Project:
    if project_id:
        p = db.query(Project).filter(Project.id == project_id).first()
    elif name:
        # MySQL is case-insensitive by default for utf8mb4_general_ci;
        # use `like` (NOT `ilike` which is Postgres-only).
        p = db.query(Project).filter(Project.name.like(f"%{name}%")).first()
    else:
        raise ValueError("Provide project_id or name")
    if not p:
        raise ValueError("Project not found")
    return p


def list_projects(db: Session, status: str = None) -> Dict[str, Any]:
    q = db.query(Project)
    if status:
        q = q.filter(Project.status == status)
    projects = q.all()
    return {
        "count": len(projects),
        "projects": [
            {"id": p.id, "name": p.name, "status": p.status,
             "budget": float(p.budget), "revenue": float(p.revenue)}
            for p in projects
        ],
    }


def get_project(db: Session, project_id: int = None, name: str = None) -> Dict[str, Any]:
    p = _resolve_project(db, project_id, name)
    return {
        "id": p.id, "name": p.name, "description": p.description,
        "budget": float(p.budget), "revenue": float(p.revenue),
        "start_date": str(p.start_date), "end_date": str(p.end_date),
        "status": p.status,
    }


def get_project_financials(db: Session, project_id: int) -> Dict[str, Any]:
    p = _resolve_project(db, project_id=project_id)
    current_cost = float(sum(c.amount for c in p.costs))
    tasks = [{"status": t.status, "completion_pct": float(t.completion_pct)} for t in p.tasks]
    progress = calculate_task_progress(tasks)
    completion = progress["avg_completion"] if progress["total"] else 0.0
    financials = calculate_project_financials(
        revenue=float(p.revenue), budget=float(p.budget),
        current_cost=current_cost, completion_percentage=completion,
    )
    return {
        "project_id": p.id, "project_name": p.name,
        "current_cost": round(current_cost, 2),
        "completion_pct": completion,
        **financials,
        "costs_by_category": aggregate_costs_by_category(
            [{"category": c.category, "amount": float(c.amount)} for c in p.costs]
        ),
    }


def get_project_costs(db: Session, project_id: int) -> Dict[str, Any]:
    p = _resolve_project(db, project_id=project_id)
    return {
        "project_id": p.id,
        "costs": [
            {"id": c.id, "category": c.category, "amount": float(c.amount),
             "description": c.description, "date": str(c.date)}
            for c in p.costs
        ],
    }


def get_project_tasks(db: Session, project_id: int) -> Dict[str, Any]:
    p = _resolve_project(db, project_id=project_id)
    return {
        "project_id": p.id,
        "tasks": [
            {"id": t.id, "name": t.name, "status": t.status,
             "due_date": str(t.due_date), "completion_pct": float(t.completion_pct)}
            for t in p.tasks
        ],
    }


def get_risk_assessment(db: Session, project_id: int) -> Dict[str, Any]:
    p = _resolve_project(db, project_id=project_id)
    current_cost = float(sum(c.amount for c in p.costs))
    tasks = [{"status": t.status, "completion_pct": float(t.completion_pct)} for t in p.tasks]
    progress = calculate_task_progress(tasks)
    completion = progress["avg_completion"] if progress["total"] else 0.0
    financials = calculate_project_financials(float(p.revenue), float(p.budget), current_cost, completion)
    schedule = {"on_track": completion >= 50}  # simplified
    risk = compute_risk_score(financials, schedule, progress)
    return {"project_id": p.id, **risk}


def search_documents_tool(query: str, top_k: int = 4) -> Dict[str, Any]:
    from app.rag.retrieval import retrieve
    results = retrieve(query=query, top_k=top_k)
    return {"query": query, "results": results}


# ---------- Dispatcher ----------

TOOL_REGISTRY: Dict[str, Callable] = {
    "list_projects": lambda db, args: list_projects(db, args.get("status")),
    "get_project": lambda db, args: get_project(db, args.get("project_id"), args.get("name")),
    "get_project_financials": lambda db, args: get_project_financials(db, args["project_id"]),
    "get_project_costs": lambda db, args: get_project_costs(db, args["project_id"]),
    "get_project_tasks": lambda db, args: get_project_tasks(db, args["project_id"]),
    "get_risk_assessment": lambda db, args: get_risk_assessment(db, args["project_id"]),
    "search_documents": lambda db, args: search_documents_tool(args["query"], args.get("top_k", 4)),
}


def execute_tool(db: Session, name: str, arguments: str) -> Dict[str, Any]:
    try:
        args = json.loads(arguments) if arguments else {}
    except json.JSONDecodeError:
        return {"error": f"Invalid JSON arguments: {arguments}"}
    fn = TOOL_REGISTRY.get(name)
    if not fn:
        return {"error": f"Unknown tool: {name}"}
    try:
        return fn(db, args)
    except Exception as e:
        logger.exception(f"Tool {name} failed")
        return {"error": str(e)}