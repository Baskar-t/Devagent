class StrategySelector:
    def __init__(self, llm):
        self.llm = llm

    def select(self, goal_spec: dict, repo_summary: dict, risk: dict) -> dict:
        features = [f.lower() for f in goal_spec.get("features", [])]
        important_files = repo_summary.get("important_files", [])

        if risk.get("risk_level") == "HIGH":
            strategy = "incremental_extension"
            reason = "High-risk changes should prefer controlled extension over broad refactor."
        elif any("api" in f or "report" in f for f in features):
            strategy = "extend_existing_service"
            reason = "Feature can likely fit into the existing service layout."
        elif important_files:
            strategy = "modular_addition"
            reason = "Workspace has a recognizable structure, so new modules can be added cleanly."
        else:
            strategy = "bootstrap_new_module"
            reason = "Workspace is minimal, so bootstrap-first is appropriate."

        return {
            "implementation_strategy": strategy,
            "strategy_reason": reason,
        }
