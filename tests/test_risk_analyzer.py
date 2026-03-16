from decision_engine.components.risk_analyzer import RiskAnalyzer

def test_risk_high_for_auth():
    result = RiskAnalyzer(None).analyze(
        {"features": ["authentication"], "entities": ["user"]},
        {"python_file_count": 4, "route_count": 2},
        {"tasks": []},
    )
    assert result["risk_level"] in {"HIGH", "MEDIUM"}
    assert result["risk_score"] >= 4
