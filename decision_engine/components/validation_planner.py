class ValidationPlanner:
    def __init__(self, llm):
        self.llm = llm

    def plan(self, goal_spec: dict, repo_summary: dict, risk: dict, strategy: dict) -> dict:
        tests = ["compile_check", "import_smoke_test"]

        features = [f.lower() for f in goal_spec.get("features", [])]
        if any("auth" in f or "login" in f for f in features):
            tests.extend(["unit_tests", "security_smoke_tests"])
        else:
            tests.append("unit_tests")

        if any("report" in f or "export" in f for f in features):
            tests.append("api_smoke_tests")

        if risk.get("risk_level") == "HIGH":
            tests.append("integration_review")

        tests = list(dict.fromkeys(tests))

        return {
            "tests_required": tests,
            "validation_mode": "strict" if risk.get("risk_level") == "HIGH" else "standard",
        }
