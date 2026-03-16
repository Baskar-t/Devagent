class JiraRequirementClient:
    """Simple v12 integration stub for pasted Jira issue/story content."""

    def extract_requirement_text(self, issue_key: str, summary: str, description: str, acceptance_criteria: str = "") -> str:
        parts = []
        if issue_key:
            parts.append(f"Issue: {issue_key}")
        if summary:
            parts.append(f"Summary: {summary}")
        if description:
            parts.append(f"Description: {description}")
        if acceptance_criteria:
            parts.append(f"Acceptance Criteria: {acceptance_criteria}")
        return "\n".join(parts).strip()
