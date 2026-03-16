from integrations.connectors.slack_connector import SlackConnector

def test_slack_connector_returns_shape():
    result = SlackConnector().execute_or_prepare("Demo", {
        "engineering_metrics": {"quality_score": 80},
        "test_results": {"passed_count": 1},
        "impact_analysis": {"impact_level": "LOW"},
        "decision_analysis": {"risk": {"risk_level": "MEDIUM"}},
    })
    assert "mode" in result
    assert "status" in result
