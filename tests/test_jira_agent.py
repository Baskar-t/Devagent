from agents.jira_agent import JiraAgent

def test_jira_agent_normalizes_goal():
    result = JiraAgent().ingest("FIN-241 Add export feature\nAcceptance: CSV export")
    assert result["integration_source"] == "jira"
    assert "FIN-241" in result["normalized_goal"]
