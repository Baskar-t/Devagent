import shutil
import subprocess

class TerraformExecutionEngine:
    def run(self, workspace_path: str) -> dict:
        if not shutil.which("terraform"):
            return {"mode": "unavailable", "status": "skipped", "reason": "terraform not installed", "steps": []}
        steps = []
        commands = [["terraform", "init", "-input=false"], ["terraform", "fmt", "-check"], ["terraform", "validate"]]
        try:
            for cmd in commands:
                result = subprocess.run(cmd, cwd=workspace_path, capture_output=True, text=True, timeout=60)
                steps.append({"command": " ".join(cmd), "returncode": result.returncode, "stdout": result.stdout, "stderr": result.stderr, "status": "passed" if result.returncode == 0 else "failed"})
                if result.returncode != 0:
                    return {"mode": "real_execution", "status": "failed", "steps": steps}
            return {"mode": "real_execution", "status": "passed", "steps": steps}
        except Exception as e:
            return {"mode": "execution_error", "status": "failed", "error": str(e), "steps": steps}
