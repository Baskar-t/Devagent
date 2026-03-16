class JiraConnector:
    def parse_story(self, text: str) -> dict:
        text = (text or "").strip()
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
        title = lines[0] if lines else "Jira Story"
        acceptance = [ln for ln in lines[1:] if ln.lower().startswith(("acceptance", "-", "*"))]
        return {
            "source": "jira",
            "title": title,
            "raw_text": text,
            "acceptance_criteria": acceptance,
        }
