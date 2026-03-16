from app.services import task_service, task_attempt_service, memory_service, project_service, run_event_service
from workspace.workspace_context import WorkspaceContext
from engine.error_classifier import ErrorClassifier
from engine.output_validator import OutputValidator

class ExecutionEngine:
    def __init__(self, db, coder, debugger, evaluator, workspace_builder, code_executor, state_manager, project_id: int, run_id: int):
        self.db = db
        self.coder = coder
        self.debugger = debugger
        self.evaluator = evaluator
        self.workspace_builder = workspace_builder
        self.code_executor = code_executor
        self.state_manager = state_manager
        self.project_id = project_id
        self.run_id = run_id
        self.workspace_context = WorkspaceContext()
        self.error_classifier = ErrorClassifier()
        self.output_validator = OutputValidator()

    def execute_with_retry(self, goal_spec: dict, run, task, max_retries: int = 3) -> dict:
        self.state_manager.transition_task(task, "RUNNING")
        self.db.commit()
        self.db.refresh(task)

        run_event_service.log_event(self.db, self.run_id, "task_started", f"Task started: {task.title}", {"task_key": task.task_key, "task_type": task.task_type}, task.id)

        latest_files = {}
        last_result = {"success": False, "output": "No execution yet"}

        for attempt_no in range(1, max_retries + 1):
            workspace_context = self.workspace_context.summarize(run.workspace_path)
            workspace_context["current_task"] = task.title

            task_service.increment_attempt_count(self.db, task)
            attempt = task_attempt_service.create_attempt(
                self.db,
                task_id=task.id,
                attempt_no=attempt_no,
                agent_name="coder" if attempt_no == 1 else "debugger",
                input_json={"task": task.title, "goal_spec": goal_spec, "workspace_context": workspace_context},
            )

            run_event_service.log_event(
                self.db,
                self.run_id,
                "task_attempt",
                f"Attempt {attempt_no} for task {task.title}",
                {"attempt_no": attempt_no, "agent": attempt.agent_name},
                task.id,
            )

            if attempt_no == 1:
                generated = self.coder.run(
                    goal_spec,
                    {
                        "task_key": task.task_key,
                        "task_type": task.task_type,
                        "title": task.title,
                        "description": task.description,
                    },
                    workspace_context,
                )
            else:
                error_type = self.error_classifier.classify(last_result)
                generated = self.debugger.run(
                    {
                        "task_key": task.task_key,
                        "task_type": task.task_type,
                        "title": task.title,
                        "description": task.description,
                        "error_type": error_type,
                    },
                    latest_files,
                    last_result.get("output", ""),
                )
                run_event_service.log_event(
                    self.db,
                    self.run_id,
                    "debug_retry",
                    f"Debugger retry for task {task.title}",
                    {"attempt_no": attempt_no, "error_type": error_type},
                    task.id,
                )

            latest_files = generated.get("files", {})

            # persist first
            self.workspace_builder.write_files(run.workspace_path, latest_files)

            first_path = ""
            for path, content in latest_files.items():
                project_service.save_project_file(self.db, self.project_id, path, content)
                first_path = first_path or path
                task.output_file_path = path
            self.db.commit()
            self.db.refresh(task)

            validation = self.output_validator.validate(latest_files)
            if not validation["valid"]:
                last_result = {"success": False, "output": "; ".join(validation["issues"]), "mode": "validation"}
                task_attempt_service.fail_attempt(self.db, attempt, error_text=last_result["output"], sandbox_result_json=last_result)
                if attempt_no < max_retries:
                    task.status = "FAILED"
                    self.db.commit()
                    self.db.refresh(task)
                    self.state_manager.transition_task(task, "RETRYING")
                    self.db.commit()
                    self.db.refresh(task)
                    self.state_manager.transition_task(task, "RUNNING")
                    self.db.commit()
                    self.db.refresh(task)
                    continue
                break

            entry_file = first_path or "main.py"
            if entry_file.endswith(".txt") or entry_file.endswith(".md"):
                if self.workspace_builder.file_exists(run.workspace_path, "app/main.py"):
                    entry_file = "app/main.py"
                elif self.workspace_builder.file_exists(run.workspace_path, "main.py"):
                    entry_file = "main.py"

            last_result = self.code_executor.run_workspace_entry(run.workspace_path, entry_file)

            if last_result["success"]:
                evaluation = self.evaluator.run(
                    {"task_key": task.task_key, "task_type": task.task_type, "title": task.title},
                    latest_files,
                    last_result,
                )
                task_attempt_service.complete_attempt(
                    self.db,
                    attempt,
                    output_json={"generated": generated, "evaluation": evaluation},
                    sandbox_result_json=last_result,
                    status="SUCCESS",
                )
                task.result_json = str({"generated": generated, "evaluation": evaluation})
                self.state_manager.transition_task(task, "DONE")
                self.db.commit()
                self.db.refresh(task)

                memory_service.save_artifact(
                    self.db,
                    run_id=self.run_id,
                    artifact_type="task_success",
                    title=task.title,
                    content_json={"generated": generated, "evaluation": evaluation, "sandbox": last_result},
                    tags=[task.task_key, task.task_type, "success"],
                    source_task_id=task.id,
                )
                run_event_service.log_event(
                    self.db,
                    self.run_id,
                    "task_completed",
                    f"Task completed: {task.title}",
                    {"sandbox_mode": last_result.get("mode"), "quality_score": evaluation.get("quality_score")},
                    task.id,
                )
                return {"success": True, "evaluation": evaluation, "sandbox": last_result}

            task_attempt_service.fail_attempt(
                self.db,
                attempt,
                error_text=last_result.get("output", "Unknown error"),
                sandbox_result_json=last_result,
            )

            if attempt_no < max_retries:
                task.status = "FAILED"
                self.db.commit()
                self.db.refresh(task)
                self.state_manager.transition_task(task, "RETRYING")
                self.db.commit()
                self.db.refresh(task)
                self.state_manager.transition_task(task, "RUNNING")
                self.db.commit()
                self.db.refresh(task)

        task_service.fail_task(self.db, task, last_result.get("output", "Task failed"))
        memory_service.save_artifact(
            self.db,
            run_id=self.run_id,
            artifact_type="task_failure",
            title=task.title,
            content_json={"error": last_result},
            tags=[task.task_key, task.task_type, "failure"],
            source_task_id=task.id,
        )
        run_event_service.log_event(
            self.db,
            self.run_id,
            "task_failed",
            f"Task failed: {task.title}",
            {"output": last_result.get("output", ""), "mode": last_result.get("mode")},
            task.id,
        )
        return {"success": False, "sandbox": last_result}
