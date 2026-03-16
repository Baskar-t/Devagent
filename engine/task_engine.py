import json

class TaskEngine:
    def initialize_ready_tasks(self, db, tasks: list):
        for task in tasks:
            depends_on = json.loads(task.depends_on_json or "[]")
            if not depends_on:
                task.status = "READY"
        db.commit()

    def get_ready_tasks(self, tasks: list):
        return [t for t in tasks if t.status == "READY"]

    def refresh_ready_tasks(self, db, tasks: list):
        key_to_task = {t.task_key: t for t in tasks}
        for task in tasks:
            if task.status != "PENDING":
                continue
            depends_on = json.loads(task.depends_on_json or "[]")
            if all(key_to_task[d].status == "DONE" for d in depends_on if d in key_to_task):
                task.status = "READY"
        db.commit()

    def all_tasks_done(self, tasks: list) -> bool:
        return all(t.status in {"DONE", "SKIPPED"} for t in tasks)

    def has_failed_tasks(self, tasks: list) -> bool:
        return any(t.status in {"FAILED", "BLOCKED"} for t in tasks)
