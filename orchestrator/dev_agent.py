from app.core.llm import LLMClient
from agents.goal_interpreter_agent import GoalInterpreterAgent
from agents.planner_agent import PlannerAgent
from agents.coder_agent import CoderAgent
from agents.reviewer_agent import ReviewerAgent
from agents.test_agent import TestAgent
from agents.refactor_agent import RefactorAgent
from agents.jira_agent import JiraAgent
from agents.email_requirement_agent import EmailRequirementAgent
from agents.github_workflow_agent import GitHubWorkflowAgent
from agents.slack_agent import SlackAgent
from agents.clarifier_agent import ClarifierAgent
from agents.demo_goal_agent import DemoGoalAgent
from autonomous_engine.engineering_metrics import EngineeringMetrics
from autonomous_engine.repo_quality_engine import RepoQualityEngine
from autonomous_engine.security_scan_engine import SecurityScanEngine
from autonomous_engine.complexity_engine import ComplexityEngine
from autonomous_engine.build_execution_engine import BuildExecutionEngine
from autonomous_engine.test_execution_engine import TestExecutionEngine
from autonomous_engine.terraform_execution_engine import TerraformExecutionEngine
from autonomous_engine.python_quality_engine import PythonQualityEngine
from autonomous_engine.architecture_advisor import ArchitectureAdvisor
from autonomous_engine.terraform_plan_engine import TerraformPlanEngine
from multi_agent.collaboration_engine import CollaborationEngine
from engine.state_manager import StateManager
from workspace.workspace_builder import WorkspaceBuilder
from memory.memory_store import MemoryStore
from context.graph_store import GraphStore
from context.graph_builder import GraphBuilder
from context.coverage_engine import CoverageEngine
from decision_engine.decision_engine import DecisionEngine
from impact_engine.impact_engine import ImpactEngine
from app.services import run_service, task_service, run_event_service, project_service, repo_service, graph_service
from repo.repo_scanner import RepoScanner
from repo.ast_analyzer import ASTAnalyzer
from repo.symbol_index import SymbolIndex
from repo.dependency_graph import DependencyGraph
from repo.route_mapper import RouteMapper
from repo.test_mapper import TestMapper
from repo.repo_summary import RepoSummary

class DevAgent:
    def __init__(self):
        llm = LLMClient()
        self.goal_interpreter = GoalInterpreterAgent(llm)
        self.planner = PlannerAgent(llm)
        self.coder = CoderAgent(llm)
        self.reviewer = ReviewerAgent(llm)
        self.clarifier = ClarifierAgent()
        self.demo_goal_agent = DemoGoalAgent()
        self.test_agent = TestAgent()
        self.refactor_agent = RefactorAgent()
        self.jira_agent = JiraAgent()
        self.email_agent = EmailRequirementAgent()
        self.github_agent = GitHubWorkflowAgent()
        self.slack_agent = SlackAgent()
        self.metrics = EngineeringMetrics()
        self.repo_quality = RepoQualityEngine()
        self.security_scan = SecurityScanEngine()
        self.complexity = ComplexityEngine()
        self.build_execution = BuildExecutionEngine()
        self.test_execution = TestExecutionEngine()
        self.terraform_execution = TerraformExecutionEngine()
        self.python_quality = PythonQualityEngine()
        self.architecture_advisor = ArchitectureAdvisor()
        self.terraform_plan_engine = TerraformPlanEngine()
        self.collaboration = CollaborationEngine()
        self.decision_engine = DecisionEngine(llm)
        self.impact_engine = ImpactEngine()
        self.state_manager = StateManager()
        self.workspace_builder = WorkspaceBuilder()
        self.memory_store = MemoryStore()
        self.graph_store = GraphStore()
        self.graph_builder = GraphBuilder(self.graph_store)
        self.coverage_engine = CoverageEngine()
        self.repo_scanner = RepoScanner()
        self.ast_analyzer = ASTAnalyzer()
        self.symbol_index = SymbolIndex()
        self.dependency_graph = DependencyGraph()
        self.route_mapper = RouteMapper()
        self.test_mapper = TestMapper()
        self.repo_summary = RepoSummary()

    def _resolve_goal(self, goal_text: str, integration_payload: dict | None) -> dict:
        integration_payload = integration_payload or {}
        workflow = []
        resolved_goal = (goal_text or "").strip()

        jira_story_text = (integration_payload.get("jira_story_text") or "").strip()
        email_text = (integration_payload.get("email_text") or "").strip()
        github_issue_text = (integration_payload.get("github_issue_text") or "").strip()
        gmail_query = (integration_payload.get("gmail_query") or "").strip()

        if jira_story_text:
            jira_result = self.jira_agent.ingest(jira_story_text)
            workflow.append(jira_result)
            if not resolved_goal:
                resolved_goal = jira_result["normalized_goal"]

        if email_text:
            email_result = self.email_agent.ingest(email_text)
            workflow.append(email_result)
            if not resolved_goal:
                resolved_goal = email_result["normalized_goal"]

        if gmail_query:
            gmail_result = self.email_agent.ingest_from_gmail_query(gmail_query)
            workflow.append(gmail_result)
            if not resolved_goal and gmail_result.get("normalized_goal"):
                resolved_goal = gmail_result["normalized_goal"]

        if github_issue_text:
            workflow.append({
                "integration_source": "github_issue",
                "parsed": {"raw_text": github_issue_text},
                "normalized_goal": github_issue_text.strip(),
            })
            if not resolved_goal:
                resolved_goal = github_issue_text.strip()

        if not resolved_goal:
            resolved_goal = "Build a modular SaaS application with API and reporting."

        return {"goal_text": resolved_goal, "integration_workflow": workflow}

    def _refresh_repo_intelligence(self, db, run):
        scan = self.repo_scanner.scan(run.workspace_path)
        analyses = [self.ast_analyzer.analyze_file(run.workspace_path, p) for p in scan.get("python_files", []) + scan.get("test_files", [])]
        symbols = self.symbol_index.build(analyses)
        deps = self.dependency_graph.build(analyses)
        routes = self.route_mapper.build(analyses)
        test_map = self.test_mapper.build(scan)
        summary = self.repo_summary.summarize(scan, analyses, routes, symbols, deps, test_map)

        repo_service.save_repo_snapshot(db, run.id, run.workspace_path, summary)
        repo_service.replace_repo_symbols(db, run.id, symbols)

        self.graph_store.add_node(db, run.id, "repo:workspace", "repo_snapshot", run.workspace_path, summary)
        for item in scan.get("python_files", []) + scan.get("test_files", []):
            self.graph_store.add_node(db, run.id, f"file:{item}", "file", item, {"path": item})
            self.graph_store.add_edge(db, run.id, "repo:workspace", f"file:{item}", "contains", {})
        return {"scan": scan, "analyses": analyses, "symbols": symbols, "deps": deps, "routes": routes, "summary": summary}

    def start(self, db, project_id: int, goal_text: str, integration_payload: dict | None = None) -> dict:
        goal_resolution = self._resolve_goal(goal_text, integration_payload)
        resolved_goal_text = goal_resolution["goal_text"]
        integration_workflow = goal_resolution["integration_workflow"]

        run = run_service.create_run(db, project_id=project_id, goal_text=resolved_goal_text)
        run_event_service.log_event(db, run.id, "run_created", "Run created", {"project_id": project_id})

        goal_spec = {}
        plan = {}
        clarification = {}

        try:
            self.state_manager.transition_run(run, "INTERPRETING")
            db.commit(); db.refresh(run)

            goal_spec = self.goal_interpreter.run(resolved_goal_text)
            clarification = self.clarifier.run(resolved_goal_text, goal_spec)
            run_service.save_goal_spec(db, run, goal_spec)

            self.memory_store.save(db, run.id, "goal_spec", "Goal Spec", goal_spec, ["goal_spec"])
            self.memory_store.save(db, run.id, "clarification_summary", "Clarification Summary", clarification, ["clarification", "v23"])
            run_event_service.log_event(db, run.id, "clarification_summary", "Clarification analysis completed", clarification)
            self.graph_builder.build_from_goal(db, run.id, goal_spec)

            self.state_manager.transition_run(run, "PLANNING")
            db.commit(); db.refresh(run)

            plan = self.planner.run(goal_spec)
            run_service.save_plan(db, run, plan)
            self.memory_store.save(db, run.id, "task_plan", "Task Plan", plan, ["task_plan"])
            self.graph_builder.build_from_plan(db, run.id, plan)

            tasks = task_service.create_tasks(db, run.id, plan.get("tasks", []))
            run.workspace_path = self.workspace_builder.create_workspace(run.id)
            db.commit(); db.refresh(run)

            self.state_manager.transition_run(run, "READY")
            db.commit(); db.refresh(run)
            self.state_manager.transition_run(run, "EXECUTING")
            db.commit(); db.refresh(run)

            for task in tasks:
                generated = self.coder.run(goal_spec, {
                    "task_type": task.task_type,
                    "task_key": task.task_key,
                    "title": task.title,
                }, {"workspace_path": run.workspace_path})

                files = generated.get("files", {}) or {}
                for rel_path, content in files.items():
                    self.workspace_builder.write_file(run.workspace_path, rel_path, content)
                    project_service.save_project_file(db, project_id, rel_path, content)
                    task.output_file_path = rel_path

                task.status = "DONE"
                task.attempt_count = (task.attempt_count or 0) + 1
                task.result_json = "{}"
                db.commit()
                db.refresh(task)
                self.graph_builder.build_from_task_result(db, run.id, task, files, {"status": "generated"})

            repo_data = self._refresh_repo_intelligence(db, run)

            decision = self.decision_engine.analyze(goal_spec, repo_data["summary"], plan)
            impact_analysis = self.impact_engine.analyze(
                repo_data["summary"],
                repo_data["symbols"],
                graph_service.get_all_edges(db, run.id),
                project_service.list_project_files(db, project_id),
            )

            simulated_test_results = self.test_agent.generate_and_run(run.workspace_path, repo_data["summary"])
            real_test_execution = self.test_execution.run(run.workspace_path)
            terraform_execution = self.terraform_execution.run(run.workspace_path) if goal_spec.get("platform") == "cloud" else {"mode": "not_applicable", "status": "skipped"}
            terraform_plan_summary = self.terraform_plan_engine.summarize(run.workspace_path) if goal_spec.get("platform") == "cloud" else {"mode": "not_applicable", "status": "skipped"}
            python_quality = self.python_quality.run(run.workspace_path) if goal_spec.get("platform") == "web" else {"checks": [], "quality_score": None}

            build_summary = self.build_execution.run(run.workspace_path, goal_spec)
            refactor_summary = self.refactor_agent.analyze(run.workspace_path)
            repo_quality = self.repo_quality.analyze(run.workspace_path)
            complexity_summary = self.complexity.analyze(run.workspace_path)
            security_summary = self.security_scan.analyze(run.workspace_path)
            architecture_advisor = self.architecture_advisor.summarize(goal_spec, {})

            engineering_metrics = self.metrics.compute(repo_data["summary"], decision, impact_analysis, simulated_test_results, refactor_summary)
            engineering_metrics["repo_quality"] = repo_quality
            engineering_metrics["complexity"] = complexity_summary
            engineering_metrics["security"] = security_summary
            engineering_metrics["python_quality"] = python_quality
            engineering_metrics["real_test_execution"] = real_test_execution
            engineering_metrics["terraform_execution"] = terraform_execution

            project = project_service.get_project_by_id(db, project_id)
            project_name = project.name if project else f"project-{project_id}"
            connector_input = {
                "tasks": [{"task_key": t.task_key, "status": t.status} for t in tasks],
                "impact_analysis": impact_analysis,
                "engineering_metrics": engineering_metrics,
                "test_results": simulated_test_results,
                "real_test_execution": real_test_execution,
                "decision_analysis": decision,
            }
            github_workflow = self.github_agent.prepare(project_name, connector_input, workspace_path=run.workspace_path)
            slack_message = self.slack_agent.prepare(project_name, connector_input)
            integration_summary = {
                "upstream_inputs": integration_workflow,
                "github_workflow": github_workflow,
                "slack_message": slack_message,
                "connector_status": {
                    "gmail": {
                        "mode": next((item.get("mode") for item in integration_workflow if item.get("integration_source") == "gmail"), "not_used"),
                        "status": next((item.get("status") for item in integration_workflow if item.get("integration_source") == "gmail"), "not_used"),
                    },
                    "github": {"mode": github_workflow.get("mode"), "status": github_workflow.get("status")},
                    "slack": {"mode": slack_message.get("mode"), "status": slack_message.get("status")},
                },
            }

            multi_agent_summary = self.collaboration.run(
                goal_spec=goal_spec,
                repo_summary=repo_data["summary"],
                plan=plan,
                decision_analysis=decision,
                impact_analysis=impact_analysis,
                engineering_metrics=engineering_metrics,
                refactor_summary=refactor_summary,
            )

            pipeline = [{"phase": "generate_execute", "task_key": t.task_key, "title": t.title} for t in tasks]
            pipeline.extend([
                {"phase": "terraform_plan_summary", "task_key": "terraform_plan_engine", "title": "Terraform Plan Summary"},
                {"phase": "architecture_advisor", "task_key": "architecture_advisor", "title": "Architecture Advisor"},
                {"phase": "real_test_execution", "task_key": "test_execution", "title": "Real Pytest Execution"},
                {"phase": "terraform_validation", "task_key": "terraform_execution", "title": "Terraform Validation"},
                {"phase": "python_quality", "task_key": "python_quality", "title": "Python Quality Analysis"},
                {"phase": "integration_outputs", "task_key": "enterprise_integrations", "title": "Execute/Prepare GitHub/Slack Integrations"},
                {"phase": "multi_agent_collaboration", "task_key": "collaboration_engine", "title": "Multi-Agent Collaboration"},
            ])

            result_json = {
                "goal_spec": goal_spec,
                "classifier_summary": goal_spec.get("classifier_summary", {}),
                "clarification_summary": clarification,
                "plan": plan,
                "decision_analysis": decision,
                "impact_analysis": impact_analysis,
                "test_results": simulated_test_results,
                "real_test_execution": real_test_execution,
                "terraform_execution": terraform_execution,
                "terraform_plan_summary": terraform_plan_summary,
                "python_quality": python_quality,
                "build_execution": build_summary,
                "refactor_summary": refactor_summary,
                "repo_quality": repo_quality,
                "complexity_summary": complexity_summary,
                "security_summary": security_summary,
                "architecture_advisor": architecture_advisor,
                "engineering_metrics": engineering_metrics,
                "integration_summary": integration_summary,
                "multi_agent_summary": multi_agent_summary,
                "demo_goals": self.demo_goal_agent.catalog(),
                "autonomous_pipeline": pipeline,
                "tasks": [{"task_key": t.task_key, "task_type": t.task_type, "title": t.title, "status": t.status, "attempt_count": t.attempt_count} for t in tasks],
                "workspace_path": run.workspace_path,
                "uncovered_requirements": self.coverage_engine.uncovered_requirements(db, run.id),
                "repo_summary": repo_data["summary"],
            }
            result_json["review"] = self.reviewer.run(result_json)

            run_service.finalize_run(db, run, result_json)
            return {"run_id": run.id, "status": "COMPLETED", "result": result_json}

        except Exception as e:
            partial_result = {
                "goal_spec": goal_spec,
                "classifier_summary": goal_spec.get("classifier_summary", {}) if goal_spec else {},
                "plan": plan,
                "clarification_summary": clarification,
                "error": str(e),
                "workspace_path": getattr(run, "workspace_path", ""),
            }
            run_service.fail_run(db, run, str(e), partial_result=partial_result)
            return {"run_id": run.id, "status": "FAILED", "result": partial_result}
