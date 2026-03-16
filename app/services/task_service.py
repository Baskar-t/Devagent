import json
from sqlalchemy.orm import Session
from app.models.task import Task

def create_tasks(db: Session, run_id: int, tasks: list[dict]) -> list[Task]:
    created = []
    for item in tasks:
        row = Task(
            run_id=run_id,
            task_key=item["task_key"],
            task_type=item.get("task_type", "general"),
            title=item["title"],
            description=item["description"],
            depends_on_json=json.dumps(item.get("depends_on", [])),
            priority=item.get("priority", 1),
            sequence_no=item.get("sequence_no", 1),
            status="PENDING",
        )
        db.add(row)
        created.append(row)
    db.commit()
    for row in created:
        db.refresh(row)
    return created

def get_tasks_for_run(db: Session, run_id: int) -> list[Task]:
    return db.query(Task).filter(Task.run_id == run_id).order_by(Task.sequence_no.asc(), Task.id.asc()).all()

def increment_attempt_count(db: Session, task: Task):
    task.attempt_count += 1
    db.commit()
    db.refresh(task)
    return task

def fail_task(db: Session, task: Task, error_text: str):
    task.status = "FAILED"
    task.error_text = error_text
    db.commit()
    db.refresh(task)
    return task
