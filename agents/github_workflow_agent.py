from integrations.connectors.github_connector import GitHubConnector

class GitHubWorkflowAgent:
    def __init__(self):
        self.connector = GitHubConnector()

    def prepare(self, project_name: str, result_json: dict, workspace_path: str | None = None) -> dict:
        result = self.connector.execute_or_prepare(project_name, result_json, workspace_path=workspace_path)
        result["workflow_shape"] = [
            "create_branch",
            "generate_code",
            "run_quality_checks",
            "commit_and_push",
            "create_pr",
        ]
        return result
