import requests
from app.core.config import GMAIL_ACCESS_TOKEN

class GmailConnector:
    def fetch_messages(self, query: str = "is:unread", max_results: int = 5) -> dict:
        if not GMAIL_ACCESS_TOKEN:
            return {
                "mode": "dry_run",
                "status": "not_configured",
                "messages": [
                    {
                        "id": "demo-message-1",
                        "subject": "Expense Export Request",
                        "body": "We need the ability to export monthly expense reports to CSV.",
                    }
                ],
            }

        headers = {"Authorization": f"Bearer {GMAIL_ACCESS_TOKEN}"}
        params = {"q": query, "maxResults": max_results}
        try:
            resp = requests.get(
                "https://gmail.googleapis.com/gmail/v1/users/me/messages",
                headers=headers,
                params=params,
                timeout=30,
            )
            resp.raise_for_status()
            data = resp.json()
            return {
                "mode": "live",
                "status": "fetched",
                "messages": data.get("messages", []),
            }
        except Exception as e:
            return {
                "mode": "live",
                "status": "error",
                "error": str(e),
                "messages": [],
            }

    def parse_requirement_text(self, email_text: str) -> dict:
        text = (email_text or "").strip()
        subject = "Requirement Email"
        for line in text.splitlines():
            if line.lower().startswith("subject:"):
                subject = line.split(":", 1)[1].strip() or subject
                break
        return {"source": "gmail", "subject": subject, "body": text}
