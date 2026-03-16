from app.services import graph_service

class ImpactAnalyzer:
    def impacted_files_for_task(self, db, run_id: int, task_key: str):
        edges = graph_service.get_edges_from(db, run_id, f"task:{task_key}")
        return [e.to_node_key for e in edges if e.relation == "edits"]
