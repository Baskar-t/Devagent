import shutil
import subprocess

class PythonQualityEngine:
    def _run_tool(self, cmd, cwd):
        if not shutil.which(cmd[0]):
            return {"tool": cmd[0], "status": "unavailable", "stdout": "", "stderr": "tool not installed", "returncode": None}
        try:
            result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=60)
            return {"tool": cmd[0], "status": "passed" if result.returncode == 0 else "failed", "stdout": result.stdout, "stderr": result.stderr, "returncode": result.returncode}
        except Exception as e:
            return {"tool": cmd[0], "status": "error", "stdout": "", "stderr": str(e), "returncode": None}

    def run(self, workspace_path: str) -> dict:
        checks = [self._run_tool(["flake8", "."], workspace_path), self._run_tool(["bandit", "-r", "."], workspace_path), self._run_tool(["radon", "cc", "."], workspace_path)]
        score = 100
        for c in checks:
            if c["status"] == "failed": score -= 15
            elif c["status"] == "error": score -= 5
        return {"checks": checks, "quality_score": max(score, 0)}
