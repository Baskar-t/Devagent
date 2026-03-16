class EmailConnector:
    def parse_requirement_email(self, text: str) -> dict:
        text = (text or "").strip()
        subject = "Requirement Email"
        body = text
        for line in text.splitlines():
            if line.lower().startswith("subject:"):
                subject = line.split(":", 1)[1].strip() or subject
                break
        return {
            "source": "email",
            "subject": subject,
            "body": body,
        }
