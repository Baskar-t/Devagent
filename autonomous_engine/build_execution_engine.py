from pathlib import Path

class BuildExecutionEngine:
    def run(self, workspace_path: str, goal_spec: dict) -> dict:
        root = Path(workspace_path)
        platform = goal_spec.get("platform", "web")
        if platform == "mainframe":
            checked = [str(p.relative_to(root)) for p in root.rglob("*.cbl")] + [str(p.relative_to(root)) for p in root.rglob("*.jcl")]
            return {"mode": "simulated_build", "status": "passed", "commands": ["cobol compile simulation", "jcl submit simulation"], "artifacts_checked": checked, "logs": ["Mainframe build simulated successfully."]}
        if platform == "cloud":
            checked = [str(p.relative_to(root)) for p in root.rglob("*.tf")] + [str(p.relative_to(root)) for p in root.rglob("*.tfvars.example")]
            return {"mode": "simulated_build", "status": "passed", "commands": ["terraform fmt simulation", "terraform validate simulation"], "artifacts_checked": checked, "logs": ["Terraform validation simulated successfully."]}
        checked = [str(p.relative_to(root)) for p in root.rglob("*.py")]
        return {"mode": "simulated_build", "status": "passed", "commands": ["python syntax validation simulation", "pytest smoke simulation"], "artifacts_checked": checked, "logs": ["Python build simulated successfully."]}
