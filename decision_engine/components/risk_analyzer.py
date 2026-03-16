class RiskAnalyzer:
    def __init__(self, llm):
        self.llm = llm

    def analyze(self, goal_spec: dict, repo_summary: dict, plan: dict) -> dict:
        features = [f.lower() for f in goal_spec.get("features", [])]
        entities = [e.lower() for e in goal_spec.get("entities", [])]
        python_files = repo_summary.get("python_file_count", 0)
        route_count = repo_summary.get("route_count", 0)

        reasons = []
        score = 0

        if any("auth" in f or "login" in f for f in features):
            score += 4
            reasons.append("Touches authentication or login behavior.")
        if any("report" in f or "export" in f for f in features):
            score += 2
            reasons.append("Includes reporting or export behavior.")
        if route_count >= 3:
            score += 1
            reasons.append("Multiple routes increase integration surface.")
        if python_files >= 5:
            score += 1
            reasons.append("Multiple Python files increase change surface.")
        if any(e in {"user", "expense", "appointment", "report"} for e in entities):
            score += 1

        if score >= 5:
            level = "HIGH"
        elif score >= 3:
            level = "MEDIUM"
        else:
            level = "LOW"

        return {
            "risk_level": level,
            "risk_score": score,
            "risk_reasons": reasons or ["Standard application change profile."],
        }
