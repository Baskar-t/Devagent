from agents.email_requirement_agent import EmailRequirementAgent

def test_email_agent_normalizes_goal():
    result = EmailRequirementAgent().ingest("Subject: Export CSV\nNeed CSV export for expense reports")
    assert result["integration_source"] == "email"
    assert "Export CSV" in result["normalized_goal"]
