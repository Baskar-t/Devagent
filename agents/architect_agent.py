class ArchitectAgent:
    def analyze(self, goal_spec: dict, repo_summary: dict) -> dict:
        return {
            "agent": "architect",
            "responsibility": "architecture_design",
            "recommendation": "Prefer modular separation between routes, models, and integrations.",
            "focus": goal_spec.get("features", []),
            "repo_context": repo_summary.get("important_files", []),
        }
