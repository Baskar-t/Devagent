from integrations.gmail_client import GmailRequirementClient
from integrations.jira_client import JiraRequirementClient

class RequirementService:
    def __init__(self):
        self.gmail = GmailRequirementClient()
        self.jira = JiraRequirementClient()

    def build_goal_text(
        self,
        prompt: str,
        clarifications: str = "",
        source_type: str = "manual",
        email_subject: str = "",
        email_body: str = "",
        jira_key: str = "",
        jira_summary: str = "",
        jira_description: str = "",
        jira_acceptance: str = "",
    ) -> str:
        parts = []
        if source_type == 'email':
            extracted = self.gmail.extract_requirement_text(email_subject, email_body)
            if extracted:
                parts.append(extracted)
        elif source_type == 'jira':
            extracted = self.jira.extract_requirement_text(jira_key, jira_summary, jira_description, jira_acceptance)
            if extracted:
                parts.append(extracted)
        if prompt:
            parts.append(prompt.strip())
        if clarifications:
            parts.append(f"Clarifications: {clarifications.strip()}")
        return "\n\n".join([p for p in parts if p]).strip()
