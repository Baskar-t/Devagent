from autonomous_engine.engineering_metrics import EngineeringMetrics

def test_engineering_metrics_shape():
    result = EngineeringMetrics().compute(
        repo_summary={"route_count": 2, "symbol_count": 4, "python_file_count": 3},
        decision_analysis={"risk": {"risk_level": "MEDIUM"}},
        impact_analysis={"impact_level": "LOW"},
        test_results={"failed_count": 0},
        refactor_summary={"suggestions": ["x"]},
    )
    assert "quality_score" in result
    assert "test_pass_rate" in result
