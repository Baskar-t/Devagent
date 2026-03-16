from agents.planner_agent import PlannerAgent

class DummyLLM: pass

def test_planner_creates_specific_tasks():
    plan = PlannerAgent(DummyLLM()).run({
        'product_name': 'Expense Tracker',
        'features': ['auth', 'expense tracking', 'dashboard'],
        'entities': ['expense', 'category', 'report'],
        'roles': ['user', 'admin'],
    })
    task_types = [t['task_type'] for t in plan['tasks']]
    assert 'model' in task_types
    assert 'api' in task_types
    assert 'auth' in task_types
