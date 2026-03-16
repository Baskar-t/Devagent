class GraphBuilder:
    def __init__(self, graph_store):
        self.graph_store = graph_store

    def build_from_goal(self, db, run_id: int, goal_spec: dict):
        self.graph_store.add_node(db, run_id, "goal:root", "goal", goal_spec.get("product", "Goal"), goal_spec)
        for feature in goal_spec.get("features", []):
            req_key = f"requirement:{feature}"
            self.graph_store.add_node(db, run_id, req_key, "requirement", feature, {"feature": feature})
            self.graph_store.add_edge(db, run_id, "goal:root", req_key, "refines", {})

    def build_from_plan(self, db, run_id: int, plan: dict):
        for t in plan.get("tasks", []):
            task_key = f"task:{t['task_key']}"
            self.graph_store.add_node(db, run_id, task_key, "task", t["title"], t)
            task_type = t.get("task_type", "general")
            self.graph_store.add_node(db, run_id, f"task_type:{task_type}", "task_type", task_type, {"task_type": task_type})
            self.graph_store.add_edge(db, run_id, task_key, f"task_type:{task_type}", "typed_as", {})
            for dep in t.get("depends_on", []):
                self.graph_store.add_edge(db, run_id, task_key, f"task:{dep}", "depends_on", {})

    def build_from_task_result(self, db, run_id: int, task, generated_files: dict, evaluation: dict):
        task_key = f"task:{task.task_key}"
        for path in generated_files.keys():
            file_key = f"file:{path}"
            self.graph_store.add_node(db, run_id, file_key, "file", path, {"path": path})
            self.graph_store.add_edge(db, run_id, task_key, file_key, "edits", {})
        eval_key = f"evaluation:task:{task.task_key}"
        self.graph_store.add_node(db, run_id, eval_key, "evaluation", f"Evaluation for {task.task_key}", evaluation)
        self.graph_store.add_edge(db, run_id, task_key, eval_key, "validated_by", {})
