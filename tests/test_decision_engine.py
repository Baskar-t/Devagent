from decision_engine.decision_engine import DecisionEngine

class DummyLLM:
    pass

def test_decision_engine_returns_all_sections():
    engine = DecisionEngine(DummyLLM())
    result = engine.analyze(
        goal_spec={"features": ["authentication", "monthly reports"], "entities": ["user", "report"]},
        repo_summary={"python_file_count": 5, "route_count": 3, "important_files": ["app/main.py"]},
        plan={"tasks": []},
    )
    assert "risk" in result
    assert "strategy" in result
    assert "validation" in result
    assert "approval" in result
    assert "release" in result
