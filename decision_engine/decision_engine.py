from decision_engine.components.risk_analyzer import RiskAnalyzer
from decision_engine.components.strategy_selector import StrategySelector
from decision_engine.components.validation_planner import ValidationPlanner
from decision_engine.components.approval_router import ApprovalRouter
from decision_engine.components.release_policy import ReleasePolicy

class DecisionEngine:
    def __init__(self, llm):
        self.risk = RiskAnalyzer(llm)
        self.strategy = StrategySelector(llm)
        self.validation = ValidationPlanner(llm)
        self.approval = ApprovalRouter(llm)
        self.release = ReleasePolicy(llm)

    def analyze(self, goal_spec: dict, repo_summary: dict, plan: dict) -> dict:
        risk = self.risk.analyze(goal_spec, repo_summary, plan)
        strategy = self.strategy.select(goal_spec, repo_summary, risk)
        validation = self.validation.plan(goal_spec, repo_summary, risk, strategy)
        approval = self.approval.route(goal_spec, repo_summary, risk, strategy)
        release = self.release.plan(goal_spec, repo_summary, risk, strategy)

        return {
            "risk": risk,
            "strategy": strategy,
            "validation": validation,
            "approval": approval,
            "release": release,
        }
