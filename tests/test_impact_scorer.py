from impact_engine.components.impact_scorer import ImpactScorer

def test_impact_scorer_high_when_many_changes():
    scorer = ImpactScorer()
    result = scorer.score(
        changed_files=["a.py", "b.py", "c.py", "d.py"],
        affected_symbols=[{"symbol_name": "x"}],
        affected_routes=[{"path": "/x"}],
        tests_to_run=["compile_check", "import_smoke_test", "api_smoke_tests", "integration_review"],
    )
    assert result["impact_level"] == "HIGH"
