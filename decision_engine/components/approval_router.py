class ApprovalRouter:
    def __init__(self, llm):
        self.llm = llm

    def route(self, goal_spec: dict, repo_summary: dict, risk: dict, strategy: dict) -> dict:
        approvals = []
        features = [f.lower() for f in goal_spec.get("features", [])]

        if risk.get("risk_level") == "HIGH":
            approvals.append("engineering_manager")
        if any("auth" in f or "login" in f for f in features):
            approvals.append("security_review")
        if any("report" in f or "export" in f for f in features):
            approvals.append("product_review")

        approvals = list(dict.fromkeys(approvals))

        return {
            "approvals_required": approvals,
            "approval_mode": "manual" if approvals else "none",
        }
