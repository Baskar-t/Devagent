from integrations.connectors.github_connector import GitHubConnector

def test_github_connector_returns_shape():
    result = GitHubConnector().execute_or_prepare("Demo", {
        "tasks": [],
        "impact_analysis": {"changed_files": []},
    })
    assert "mode" in result
    assert "status" in result
