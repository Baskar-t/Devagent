from integrations.connectors.jira_connector import JiraConnector

class JiraAgent:
    def __init__(self):
        self.connector = JiraConnector()

    def ingest(self, jira_story_text: str) -> dict:
        parsed = self.connector.parse_story(jira_story_text)
        normalized_goal = parsed["title"]
        if parsed.get("acceptance_criteria"):
            normalized_goal += " with acceptance criteria: " + "; ".join(parsed["acceptance_criteria"])
        return {
            "integration_source": "jira",
            "parsed": parsed,
            "normalized_goal": normalized_goal,
        }
