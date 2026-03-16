import shutil
import subprocess

class TestExecutionEngine:
    def run(self, workspace_path: str) -> dict:
        if not shutil.which("pytest"):
            return {"mode": "unavailable", "status": "skipped", "reason": "pytest not installed", "passed_count": 0, "failed_count": 0, "stdout": "", "stderr": ""}
        try:
            result = subprocess.run(["pytest", "-q"], cwd=workspace_path, capture_output=True, text=True, timeout=60)
            stdout = result.stdout or ""
            stderr = result.stderr or ""
            return {"mode": "real_execution", "status": "passed" if result.returncode == 0 else "failed", "passed_count": stdout.count(" passed"), "failed_count": stdout.count(" failed") + stderr.count("FAILED"), "stdout": stdout, "stderr": stderr, "returncode": result.returncode}
        except Exception as e:
            return {"mode": "execution_error", "status": "failed", "error": str(e), "passed_count": 0, "failed_count": 0, "stdout": "", "stderr": ""}
