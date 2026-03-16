from engine.state_manager import StateManager

class Dummy:
    def __init__(self, status):
        self.status = status
        self.current_stage = status

def test_run_transition():
    sm = StateManager()
    run = Dummy("CREATED")
    sm.transition_run(run, "INTERPRETING")
    assert run.status == "INTERPRETING"

def test_task_transition():
    sm = StateManager()
    task = Dummy("PENDING")
    sm.transition_task(task, "READY")
    assert task.status == "READY"
