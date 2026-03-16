from pathlib import Path

class SecurityScanEngine:
    def analyze(self, workspace_path: str) -> dict:
        root = Path(workspace_path)
        findings = []
        for path in root.rglob("*.py"):
            text = path.read_text(encoding="utf-8", errors="ignore")
            if "SECRET_KEY =" in text or "password" in text.lower():
                findings.append({"file": str(path.relative_to(root)), "issue": "Review hard-coded secrets or password references."})
        return {"finding_count": len(findings), "findings": findings, "status": "pass" if not findings else "review"}
