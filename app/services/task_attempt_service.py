import json
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.task_attempt import TaskAttempt

def create_attempt(db: Session, task_id: int, attempt_no: int, agent_name: str, input_json: dict):
    row = TaskAttempt(
        task_id=task_id,
        attempt_no=attempt_no,
        agent_name=agent_name,
        input_json=json.dumps(input_json, indent=2),
        status="STARTED",
        started_at=datetime.utcnow(),
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row

def complete_attempt(db: Session, attempt: TaskAttempt, output_json: dict, sandbox_result_json: dict, status: str = "SUCCESS"):
    attempt.output_json = json.dumps(output_json, indent=2)
    attempt.sandbox_result_json = json.dumps(sandbox_result_json, indent=2)
    attempt.status = status
    attempt.completed_at = datetime.utcnow()
    db.commit()
    db.refresh(attempt)
    return attempt

def fail_attempt(db: Session, attempt: TaskAttempt, error_text: str, sandbox_result_json: dict | None = None):
    attempt.error_text = error_text
    if sandbox_result_json is not None:
        attempt.sandbox_result_json = json.dumps(sandbox_result_json, indent=2)
    attempt.status = "FAILED"
    attempt.completed_at = datetime.utcnow()
    db.commit()
    db.refresh(attempt)
    return attempt

def get_attempts_for_run(db: Session, run_id: int):
    from app.models.task import Task
    return (
        db.query(TaskAttempt)
        .join(Task, Task.id == TaskAttempt.task_id)
        .filter(Task.run_id == run_id)
        .order_by(TaskAttempt.id.asc())
        .all()
    )
