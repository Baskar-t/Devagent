import json
from collections import Counter, deque
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.deps import get_current_user_id
from app.services.run_service import get_run
from app.services.project_service import get_project
from app.services.graph_service import get_all_nodes, get_all_edges
from app.services.run_event_service import get_events_for_run
from app.services.task_service import get_tasks_for_run

router = APIRouter()

def _auth_run(request: Request, run_id: int, db: Session):
    user_id = get_current_user_id(request)
    run = get_run(db, run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    project = get_project(db, run.project_id, user_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return run, project

def _node_payload(nodes):
    out = []
    for n in nodes:
        out.append({
            "data": {
                "id": n.node_key,
                "label": n.name,
                "type": n.node_type,
                "key": n.node_key,
                "meta": json.loads(n.metadata_json or "{}"),
            }
        })
    return out

def _edge_payload(edges):
    out = []
    for idx, e in enumerate(edges, start=1):
        out.append({
            "data": {
                "id": f"edge-{idx}",
                "source": e.from_node_key,
                "target": e.to_node_key,
                "label": e.relation,
                "relation": e.relation,
                "meta": json.loads(e.metadata_json or "{}"),
            }
        })
    return out

@router.get("/runs/{run_id}/graph-data")
def get_graph_data(run_id: int, request: Request, db: Session = Depends(get_db)):
    _auth_run(request, run_id, db)
    nodes = get_all_nodes(db, run_id)
    edges = get_all_edges(db, run_id)
    return {"nodes": _node_payload(nodes), "edges": _edge_payload(edges)}

@router.get("/runs/{run_id}/visual-data")
def get_visual_data(run_id: int, request: Request, db: Session = Depends(get_db)):
    _auth_run(request, run_id, db)
    tasks = get_tasks_for_run(db, run_id)
    events = get_events_for_run(db, run_id)
    edges = get_all_edges(db, run_id)
    nodes = get_all_nodes(db, run_id)

    relation_counts = {}
    for e in edges:
        relation_counts[e.relation] = relation_counts.get(e.relation, 0) + 1

    node_type_counts = {}
    for n in nodes:
        node_type_counts[n.node_type] = node_type_counts.get(n.node_type, 0) + 1

    heatmap = []
    event_count = len(events)

    for task in tasks:
        score = 1
        if task.status == "DONE":
            score += 1
        if task.attempt_count >= 2:
            score += 1
        if task.output_file_path:
            score += 1
        heatmap.append({
            "task_key": task.task_key,
            "task_type": task.task_type,
            "status": task.status,
            "attempt_count": task.attempt_count,
            "intensity": min(score, 5),
            "output_file_path": task.output_file_path,
        })

    execution_flow = []
    for idx, task in enumerate(tasks, start=1):
        execution_flow.append({
            "step": idx,
            "task_key": task.task_key,
            "title": task.title,
            "status": task.status,
            "attempt_count": task.attempt_count,
        })

    return {
        "relation_counts": relation_counts,
        "node_type_counts": node_type_counts,
        "impact_heatmap": heatmap,
        "execution_flow": execution_flow,
        "event_count": event_count,
        "node_count": len(nodes),
        "edge_count": len(edges),
    }

@router.get("/runs/{run_id}/graph-search")
def graph_search(run_id: int, q: str, request: Request, db: Session = Depends(get_db)):
    _auth_run(request, run_id, db)
    q = (q or "").lower().strip()
    nodes = get_all_nodes(db, run_id)
    matches = []
    for n in nodes:
        hay = " ".join([n.node_key or "", n.name or "", n.node_type or "", n.metadata_json or ""]).lower()
        if q and q in hay:
            matches.append({"node_key": n.node_key, "name": n.name, "node_type": n.node_type})
    return {"matches": matches[:50]}

@router.get("/runs/{run_id}/graph-neighbors/{node_key:path}")
def graph_neighbors(run_id: int, node_key: str, request: Request, db: Session = Depends(get_db)):
    _auth_run(request, run_id, db)
    edges = get_all_edges(db, run_id)
    neighbors = []
    for e in edges:
        if e.from_node_key == node_key:
            neighbors.append({"direction": "out", "relation": e.relation, "node_key": e.to_node_key})
        if e.to_node_key == node_key:
            neighbors.append({"direction": "in", "relation": e.relation, "node_key": e.from_node_key})
    return {"node_key": node_key, "neighbors": neighbors[:100]}

@router.get("/runs/{run_id}/graph-trace/{node_key:path}")
def graph_trace(run_id: int, node_key: str, depth: int = 2, request: Request = None, db: Session = Depends(get_db)):
    _auth_run(request, run_id, db)
    edges = get_all_edges(db, run_id)

    adjacency = {}
    for e in edges:
        adjacency.setdefault(e.from_node_key, []).append((e.to_node_key, e.relation))
        adjacency.setdefault(e.to_node_key, []).append((e.from_node_key, e.relation))

    visited = {node_key}
    queue = deque([(node_key, 0)])
    trace_nodes = []
    trace_edges = []

    while queue:
        current, level = queue.popleft()
        trace_nodes.append(current)
        if level >= depth:
            continue
        for neighbor, relation in adjacency.get(current, []):
            trace_edges.append({"source": current, "target": neighbor, "relation": relation})
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, level + 1))

    return {
        "root": node_key,
        "depth": depth,
        "trace_nodes": sorted(set(trace_nodes)),
        "trace_edges": trace_edges,
    }
