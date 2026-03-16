class TesterCollaborationAgent:
    def advise(self, decision_analysis: dict, impact_analysis: dict) -> dict:
        tests = decision_analysis.get("validation", {}).get("tests_required", [])
        extra = impact_analysis.get("tests_to_run", [])
        return {
            "agent": "tester",
            "responsibility": "quality_validation",
            "recommended_tests": list(dict.fromkeys(tests + extra)),
        }
