class ReleasePolicy:
    def __init__(self, llm):
        self.llm = llm

    def plan(self, goal_spec: dict, repo_summary: dict, risk: dict, strategy: dict) -> dict:
        level = risk.get("risk_level", "LOW")
        if level == "HIGH":
            mode = "canary"
            rollback_required = True
        elif level == "MEDIUM":
            mode = "staged"
            rollback_required = True
        else:
            mode = "standard"
            rollback_required = False

        return {
            "release_mode": mode,
            "rollback_required": rollback_required,
        }
