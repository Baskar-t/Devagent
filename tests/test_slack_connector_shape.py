from integrations.connectors.slack_connector import SlackConnector

def test_slack_connector_shape():
    result = SlackConnector().execute_or_prepare("Demo Project", {"engineering_metrics": {}, "test_results": {}, "real_test_execution": {}, "impact_analysis": {}, "decision_analysis": {}})
    assert "mode" in result
    assert "status" in result
