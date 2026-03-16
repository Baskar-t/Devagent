import json
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.run import Run

def create_run(db: Session, project_id: int, goal_text: str):
    run = Run(
        project_id=project_id,
        goal_text=goal_text,
        status="CREATED",
        current_stage="CREATED",
        goal_spec_json="{}",
        plan_json="{}",
        result_json="{}",
        workspace_path="",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )
    db.add(run)
    db.commit()
    db.refresh(run)
    return run

def get_run(db: Session, run_id: int):
    return db.query(Run).filter(Run.id == run_id).first()

def list_runs_for_project(db: Session, project_id: int):
    return db.query(Run).filter(Run.project_id == project_id).order_by(Run.id.desc()).all()

def save_goal_spec(db: Session, run, goal_spec: dict):
    run.goal_spec_json = json.dumps(goal_spec, indent=2)
    run.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(run)

def save_plan(db: Session, run, plan: dict):
    run.plan_json = json.dumps(plan, indent=2)
    run.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(run)

def fail_run(db: Session, run, error_message: str, partial_result: dict | None = None):
    run.status = "FAILED"
    run.current_stage = "FAILED"
    if hasattr(run, "error_text"):
        run.error_text = error_message
    elif hasattr(run, "error_message"):
        run.error_message = error_message
    if partial_result is None:
        partial_result = {"error": error_message}
    run.result_json = json.dumps(partial_result, indent=2)
    run.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(run)

def finalize_run(db: Session, run, result_json: dict):
    run.status = "COMPLETED"
    run.current_stage = "COMPLETED"
    run.result_json = json.dumps(result_json, indent=2)
    run.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(run)
