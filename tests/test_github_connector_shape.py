from integrations.connectors.github_connector import GitHubConnector

def test_github_connector_shape():
    result = GitHubConnector().execute_or_prepare("Demo Project", {"tasks": [], "impact_analysis": {"changed_files": []}}, workspace_path=".")
    assert "mode" in result
    assert "status" in result
