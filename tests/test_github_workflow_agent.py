from agents.github_workflow_agent import GitHubWorkflowAgent

def test_github_workflow_prepares_pr():
    result = GitHubWorkflowAgent().prepare("Expense Tracker", {"tasks": [], "impact_analysis": {"changed_files": []}})
    assert result["status"] == "prepared"
    assert result["pr_title"].startswith("DevAgent PR")
