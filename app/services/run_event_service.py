import json
from sqlalchemy.orm import Session
from app.models.run_event import RunEvent

def log_event(db: Session, run_id: int, event_type: str, message: str, payload: dict | None = None, task_id: int | None = None):
    row = RunEvent(
        run_id=run_id,
        task_id=task_id,
        event_type=event_type,
        message=message,
        payload_json=json.dumps(payload or {}, indent=2),
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row

def get_events_for_run(db: Session, run_id: int):
    return db.query(RunEvent).filter(RunEvent.run_id == run_id).order_by(RunEvent.id.asc()).all()
