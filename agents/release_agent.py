class ReleaseAgent:
    def advise(self, decision_analysis: dict, engineering_metrics: dict) -> dict:
        release = decision_analysis.get("release", {})
        quality = engineering_metrics.get("quality_score", 0)
        ready = quality >= 70
        return {
            "agent": "release",
            "responsibility": "release_advice",
            "release_mode": release.get("release_mode"),
            "rollback_required": release.get("rollback_required"),
            "release_ready": ready,
        }
