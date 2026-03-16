class ReviewerCollaborationAgent:
    def summarize(self, engineering_metrics: dict, refactor_summary: dict) -> dict:
        quality = engineering_metrics.get("quality_score")
        return {
            "agent": "reviewer",
            "responsibility": "quality_review",
            "quality_score": quality,
            "review_note": "Proceed" if quality and quality >= 70 else "Needs attention",
            "refactor_suggestions": refactor_summary.get("suggestions", []),
        }
