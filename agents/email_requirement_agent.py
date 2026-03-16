from integrations.connectors.email_connector import EmailConnector
from integrations.connectors.gmail_connector import GmailConnector

class EmailRequirementAgent:
    def __init__(self):
        self.connector = EmailConnector()
        self.gmail = GmailConnector()

    def ingest(self, email_text: str) -> dict:
        parsed = self.connector.parse_requirement_email(email_text)
        normalized_goal = (parsed["subject"] + " " + parsed["body"]).strip()
        return {
            "integration_source": "email",
            "parsed": parsed,
            "normalized_goal": normalized_goal,
        }

    def ingest_from_gmail_query(self, query: str) -> dict:
        fetched = self.gmail.fetch_messages(query=query, max_results=1)
        messages = fetched.get("messages", [])
        if not messages:
            return {
                "integration_source": "gmail",
                "parsed": {"source": "gmail", "subject": "No messages found", "body": ""},
                "normalized_goal": "",
                "mode": fetched.get("mode", "dry_run"),
                "status": fetched.get("status", "empty"),
            }

        msg = messages[0]
        subject = msg.get("subject", "Requirement Email")
        body = msg.get("body", "")
        normalized_goal = f"{subject} {body}".strip()
        return {
            "integration_source": "gmail",
            "parsed": msg,
            "normalized_goal": normalized_goal,
            "mode": fetched.get("mode", "dry_run"),
            "status": fetched.get("status", "fetched"),
        }
