from agents.architect_agent import ArchitectAgent
from agents.engineer_agent import EngineerAgent
from agents.tester_collaboration_agent import TesterCollaborationAgent
from agents.reviewer_collaboration_agent import ReviewerCollaborationAgent
from agents.release_agent import ReleaseAgent

class CollaborationEngine:
    def __init__(self):
        self.architect = ArchitectAgent()
        self.engineer = EngineerAgent()
        self.tester = TesterCollaborationAgent()
        self.reviewer = ReviewerCollaborationAgent()
        self.release = ReleaseAgent()

    def run(self, goal_spec: dict, repo_summary: dict, plan: dict, decision_analysis: dict, impact_analysis: dict, engineering_metrics: dict, refactor_summary: dict) -> dict:
        architect_view = self.architect.analyze(goal_spec, repo_summary)
        engineer_view = self.engineer.plan_execution(plan)
        tester_view = self.tester.advise(decision_analysis, impact_analysis)
        reviewer_view = self.reviewer.summarize(engineering_metrics, refactor_summary)
        release_view = self.release.advise(decision_analysis, engineering_metrics)

        return {
            "architect": architect_view,
            "engineer": engineer_view,
            "tester": tester_view,
            "reviewer": reviewer_view,
            "release": release_view,
            "consensus": {
                "release_ready": release_view.get("release_ready", False),
                "quality_score": engineering_metrics.get("quality_score"),
                "recommended_tests": tester_view.get("recommended_tests", []),
            },
        }
