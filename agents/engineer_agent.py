class EngineerAgent:
    def plan_execution(self, plan: dict) -> dict:
        tasks = plan.get("tasks", [])
        return {
            "agent": "engineer",
            "responsibility": "implementation_strategy",
            "task_count": len(tasks),
            "priority_order": [t.get("task_key") for t in tasks],
        }
