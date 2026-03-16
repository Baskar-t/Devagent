from app.services import memory_service

class MemoryStore:
    def save(self, db, run_id: int, artifact_type: str, title: str, content_json: dict, tags: list[str], source_task_id: int | None = None):
        return memory_service.save_artifact(
            db,
            run_id=run_id,
            artifact_type=artifact_type,
            title=title,
            content_json=content_json,
            tags=tags,
            source_task_id=source_task_id,
        )
