from multi_agent.collaboration_engine import CollaborationEngine

def test_collaboration_engine_returns_sections():
    engine = CollaborationEngine()
    result = engine.run(
        goal_spec={"features": ["authentication"]},
        repo_summary={"important_files": ["app/main.py"]},
        plan={"tasks": [{"task_key": "create_auth"}]},
        decision_analysis={"validation": {"tests_required": ["unit_tests"]}, "release": {"release_mode": "staged", "rollback_required": True}},
        impact_analysis={"tests_to_run": ["api_smoke_tests"]},
        engineering_metrics={"quality_score": 80},
        refactor_summary={"suggestions": ["Split long files"]},
    )
    assert "architect" in result
    assert "engineer" in result
    assert "tester" in result
    assert "reviewer" in result
    assert "release" in result
    assert "consensus" in result
