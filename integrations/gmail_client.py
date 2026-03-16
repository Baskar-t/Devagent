class GmailRequirementClient:
    """Simple v12 integration stub for pasted email content."""

    def extract_requirement_text(self, email_subject: str, email_body: str) -> str:
        subject = (email_subject or "").strip()
        body = (email_body or "").strip()
        return "\n".join(part for part in [f"Subject: {subject}" if subject else "", body] if part).strip()
