from engine.task_engine import TaskEngine

class DummyTask:
    def __init__(self, task_key, status):
        self.task_key = task_key
        self.status = status

def test_ready_tasks():
    engine = TaskEngine()
    tasks = [DummyTask("a", "READY"), DummyTask("b", "PENDING")]
    ready = engine.get_ready_tasks(tasks)
    assert len(ready) == 1
    assert ready[0].task_key == "a"
