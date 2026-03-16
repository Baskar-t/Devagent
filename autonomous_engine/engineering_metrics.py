class EngineeringMetrics:
    def compute(self, repo_summary: dict, decision_analysis: dict, impact_analysis: dict, test_results: dict, refactor_summary: dict) -> dict:
        route_count = repo_summary.get("route_count", 0)
        symbol_count = repo_summary.get("symbol_count", 0)
        python_file_count = repo_summary.get("python_file_count", 0)

        quality_score = 50
        if test_results.get("failed_count", 0) == 0:
            quality_score += 15
        if route_count > 0:
            quality_score += 10
        if symbol_count > 0:
            quality_score += 10
        if python_file_count >= 3:
            quality_score += 5
        if impact_analysis.get("impact_level") == "LOW":
            quality_score += 5
        if decision_analysis.get("risk", {}).get("risk_level") == "HIGH":
            quality_score -= 5

        quality_score = max(0, min(100, quality_score))

        return {
            "quality_score": quality_score,
            "test_pass_rate": 1.0 if test_results.get("failed_count", 0) == 0 else 0.0,
            "route_count": route_count,
            "symbol_count": symbol_count,
            "python_file_count": python_file_count,
            "refactor_suggestions_count": len(refactor_summary.get("suggestions", [])),
            "impact_level": impact_analysis.get("impact_level", "unknown"),
            "risk_level": decision_analysis.get("risk", {}).get("risk_level", "unknown"),
        }
