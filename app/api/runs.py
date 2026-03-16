import json
from collections import defaultdict
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from fastapi.templating import Jinja2Templates
from app.db.session import get_db
from app.core.deps import get_current_user_id
from app.services.run_service import get_run
from app.services.task_service import get_tasks_for_run
from app.services.task_attempt_service import get_attempts_for_run
from app.services.project_service import get_project, list_project_files
from app.services.memory_service import get_run_artifacts
from app.services.run_event_service import get_events_for_run
from app.services.graph_service import get_all_nodes, get_all_edges
from app.services.repo_service import get_latest_repo_snapshot, get_repo_symbols

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

def categorize_files(files):
    groups = defaultdict(list)
    for f in files:
        path = (f.path or "").lower()
        if path.endswith((".cbl", ".cob")):
            groups["COBOL Programs"].append(f)
        elif path.endswith(".cpy"):
            groups["Copybooks"].append(f)
        elif path.endswith(".jcl"):
            groups["JCL Jobs"].append(f)
        elif path.endswith(".sql"):
            groups["SQL Scripts"].append(f)
        elif path.endswith(".tf"):
            groups["Terraform Files"].append(f)
        elif path.endswith(".py"):
            groups["Python Files"].append(f)
        elif path.endswith(".md"):
            groups["Documentation"].append(f)
        else:
            groups["Other Files"].append(f)
    return dict(groups)

def build_architecture_view(goal_spec):
    platform = goal_spec.get("platform", "web")
    if platform == "mainframe":
        return [
            {"title": "Input", "subtitle": "VSAM / source records"},
            {"title": "Processing", "subtitle": "COBOL program"},
            {"title": "Execution", "subtitle": "JCL job"},
            {"title": "Storage", "subtitle": "DB2 / output tables"},
        ]
    if platform == "cloud":
        return [
            {"title": "Provider", "subtitle": "AWS provider"},
            {"title": "Network", "subtitle": "VPC / subnet"},
            {"title": "Security", "subtitle": "Security Group"},
            {"title": "Compute", "subtitle": "EC2 instance"},
            {"title": "Outputs", "subtitle": "Instance metadata"},
        ]
    return [
        {"title": "Client", "subtitle": "UI / API consumer"},
        {"title": "Routes", "subtitle": "FastAPI endpoints"},
        {"title": "Domain", "subtitle": "models / business logic"},
        {"title": "Storage", "subtitle": "SQLite / persistence"},
    ]

def build_artifact_flow(goal_spec):
    platform = goal_spec.get("platform", "web")
    if platform == "mainframe":
        return ["Copybook", "COBOL Program", "JCL Job", "DB2 Script", "Runbook"]
    if platform == "cloud":
        return ["Provider", "Network", "Security Group", "EC2", "Variables", "Outputs"]
    return ["Models", "API Routes", "Tests", "Docs"]

def build_impact_cards(result):
    impact = result.get("impact_analysis", {}) or {}
    metrics = result.get("engineering_metrics", {}) or {}
    return [
        {"label": "Impact Level", "value": impact.get("impact_level", "unknown")},
        {"label": "Changed Files", "value": len(impact.get("changed_files", []) or [])},
        {"label": "Affected Routes", "value": len(impact.get("affected_routes", []) or [])},
        {"label": "Quality Score", "value": metrics.get("quality_score", "n/a")},
    ]

def build_graph_visual_data(graph_nodes, graph_edges):
    nodes = []
    for idx, n in enumerate(graph_nodes[:80]):
        payload = {}
        if getattr(n, "payload_json", None):
            try:
                payload = json.loads(n.payload_json)
            except Exception:
                payload = {}
        node_type = getattr(n, "node_type", "node")
        nodes.append({
            "id": getattr(n, "node_key", f"node-{idx}"),
            "label": getattr(n, "name", None) or getattr(n, "node_key", f"Node {idx+1}"),
            "type": node_type,
            "layer": {
                "goal": 0, "agent": 0,
                "task": 1,
                "file": 2,
                "route": 3, "symbol": 3, "dependency": 3,
                "repo_snapshot": 4
            }.get(node_type, 2),
            "payload": payload,
        })

    node_ids = {n["id"] for n in nodes}
    edges = []
    for e in graph_edges[:160]:
        src = getattr(e, "source_node_key", "")
        tgt = getattr(e, "target_node_key", "")
        if src in node_ids and tgt in node_ids:
            payload = {}
            if getattr(e, "payload_json", None):
                try:
                    payload = json.loads(e.payload_json)
                except Exception:
                    payload = {}
            edges.append({
                "source": src,
                "target": tgt,
                "type": getattr(e, "edge_type", "relates_to"),
                "payload": payload,
            })
    return {"nodes": nodes, "edges": edges}

@router.get("/runs/{run_id}", response_class=HTMLResponse)
def run_detail(request: Request, run_id: int, db: Session = Depends(get_db)):
    user_id = get_current_user_id(request)
    run = get_run(db, run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")

    project = get_project(db, run.project_id, user_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    snapshot = get_latest_repo_snapshot(db, run.id)
    repo_summary = json.loads(snapshot.summary_json or "{}") if snapshot else {}
    repo_symbols = get_repo_symbols(db, run.id)

    result = json.loads(run.result_json or "{}")
    goal_spec = result.get("goal_spec") or json.loads(run.goal_spec_json or "{}") or {}
    files = list_project_files(db, project.id)
    file_groups = categorize_files(files)
    graph_nodes = get_all_nodes(db, run.id)
    graph_edges = get_all_edges(db, run.id)

    classifier_summary = result.get("classifier_summary") or goal_spec.get("classifier_summary", {})
    overview = {
        "platform": goal_spec.get("platform", "unknown"),
        "languages": goal_spec.get("languages", []),
        "artifacts_required": goal_spec.get("artifacts_required", []),
        "quality_score": (result.get("engineering_metrics") or {}).get("quality_score", "n/a"),
        "risk_level": ((result.get("decision_analysis") or {}).get("risk") or {}).get("risk_level", "unknown"),
        "impact_level": (result.get("impact_analysis") or {}).get("impact_level", "unknown"),
        "status": run.status,
        "current_stage": run.current_stage,
    }

    return templates.TemplateResponse(
        "run_detail.html",
        {
            "request": request,
            "run": run,
            "project": project,
            "tasks": get_tasks_for_run(db, run.id),
            "attempts": get_attempts_for_run(db, run.id),
            "files": files,
            "file_groups": file_groups,
            "overview": overview,
            "classifier_summary": classifier_summary,
            "architecture_view": build_architecture_view(goal_spec),
            "artifact_flow": build_artifact_flow(goal_spec),
            "impact_cards": build_impact_cards(result),
            "goal_spec": goal_spec,
            "plan": result.get("plan") or json.loads(run.plan_json or "{}"),
            "result": result,
            "decision_analysis": result.get("decision_analysis", {}),
            "impact_analysis": result.get("impact_analysis", {}),
            "test_results": result.get("test_results", {}),
            "real_test_execution": result.get("real_test_execution", {}),
            "terraform_execution": result.get("terraform_execution", {}),
            "terraform_plan_summary": result.get("terraform_plan_summary", {}),
            "python_quality": result.get("python_quality", {}),
            "architecture_advisor": result.get("architecture_advisor", {}),
            "refactor_summary": result.get("refactor_summary", {}),
            "engineering_metrics": result.get("engineering_metrics", {}),
            "autonomous_pipeline": result.get("autonomous_pipeline", []),
            "integration_summary": result.get("integration_summary", {}),
            "multi_agent_summary": result.get("multi_agent_summary", {}),
            "artifacts": get_run_artifacts(db, run.id),
            "events": get_events_for_run(db, run.id),
            "graph_nodes": graph_nodes,
            "graph_edges": graph_edges,
            "graph_visual_data": build_graph_visual_data(graph_nodes, graph_edges),
            "repo_summary": repo_summary,
            "repo_symbols": repo_symbols,
        },
    )
