from integrations.connectors.slack_connector import SlackConnector

class SlackAgent:
    def __init__(self):
        self.connector = SlackConnector()

    def prepare(self, project_name: str, result_json: dict) -> dict:
        return self.connector.execute_or_prepare(project_name, result_json)
