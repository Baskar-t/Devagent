import json
from sqlalchemy.orm import Session
from app.models.memory_artifact import MemoryArtifact

def save_artifact(db: Session, run_id: int, artifact_type: str, title: str, content_json: dict, tags: list[str], source_task_id: int | None = None):
    row = MemoryArtifact(
        run_id=run_id,
        artifact_type=artifact_type,
        title=title,
        content_json=json.dumps(content_json, indent=2),
        tags_json=json.dumps(tags),
        source_task_id=source_task_id,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row

def get_run_artifacts(db: Session, run_id: int):
    return db.query(MemoryArtifact).filter(MemoryArtifact.run_id == run_id).order_by(MemoryArtifact.id.asc()).all()
