class StateManager:
    VALID_RUN_TRANSITIONS = {
        "CREATED": {"INTERPRETING", "FAILED"},
        "INTERPRETING": {"PLANNING", "FAILED"},
        "PLANNING": {"READY", "FAILED"},
        "READY": {"EXECUTING", "FAILED", "CANCELLED"},
        "EXECUTING": {"DEBUGGING", "EVALUATING", "FAILED"},
        "DEBUGGING": {"EXECUTING", "FAILED"},
        "EVALUATING": {"COMPLETED", "FAILED"},
        "COMPLETED": set(),
        "FAILED": set(),
        "CANCELLED": set(),
    }

    VALID_TASK_TRANSITIONS = {
        "PENDING": {"READY", "SKIPPED"},
        "READY": {"RUNNING", "SKIPPED"},
        "RUNNING": {"DONE", "FAILED"},
        "FAILED": {"RETRYING", "BLOCKED"},
        "RETRYING": {"RUNNING", "FAILED"},
        "DONE": set(),
        "BLOCKED": set(),
        "SKIPPED": set(),
    }

    def transition_run(self, run, target_state: str):
        current = run.status
        allowed = self.VALID_RUN_TRANSITIONS.get(current, set())
        if target_state not in allowed:
            raise ValueError(f"Invalid run state transition: {current} -> {target_state}")
        run.status = target_state
        run.current_stage = target_state

    def transition_task(self, task, target_state: str):
        current = task.status
        allowed = self.VALID_TASK_TRANSITIONS.get(current, set())
        if target_state not in allowed:
            raise ValueError(f"Invalid task state transition: {current} -> {target_state}")
        task.status = target_state
