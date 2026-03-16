import os
import subprocess
import py_compile

class CodeExecutor:
    def run_compile_check(self, workspace_path: str) -> dict:
        results = {}
        for root, _, files in os.walk(workspace_path):
            for name in files:
                if name.endswith(".py"):
                    full = os.path.join(root, name)
                    rel = os.path.relpath(full, workspace_path)
                    try:
                        py_compile.compile(full, doraise=True)
                        results[rel] = "ok"
                    except Exception as exc:
                        results[rel] = str(exc)

        success = all(v == "ok" for v in results.values()) if results else True
        return {"success": success, "results": results}

    def _read_file(self, workspace_path: str, entry_file: str) -> str:
        path = os.path.join(workspace_path, entry_file)
        if not os.path.exists(path):
            return ""
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    def _looks_like_web_app(self, code: str) -> bool:
        low = code.lower()
        markers = [
            "fastapi(",
            "from fastapi import",
            "uvicorn.run",
            "flask(",
            "from flask import",
            "app.run(",
            "django",
        ]
        return any(marker in low for marker in markers)

    def run_import_smoke_test(self, workspace_path: str, entry_file: str = "main.py") -> dict:
        module_name = os.path.splitext(os.path.basename(entry_file))[0]
        smoke_code = f'''
import importlib
m = importlib.import_module("{module_name}")
print("IMPORT_OK")
'''
        try:
            result = subprocess.run(
                ["python", "-c", smoke_code],
                cwd=workspace_path,
                capture_output=True,
                text=True,
                timeout=10,
            )
            output = (result.stdout or "") + (result.stderr or "")
            return {"success": result.returncode == 0, "output": output}
        except Exception as exc:
            return {"success": False, "output": str(exc)}

    def run_workspace_entry(self, workspace_path: str, entry_file: str = "main.py") -> dict:
        compile_result = self.run_compile_check(workspace_path)

        if not compile_result["success"]:
            return {
                "success": False,
                "output": str(compile_result["results"]),
                "mode": "compile",
                "compile": compile_result,
            }

        entry_file = os.path.basename(entry_file)
        entry_path = os.path.join(workspace_path, entry_file)

        if not os.path.exists(entry_path):
            return {
                "success": True,
                "output": f"Entry file {entry_file} not found; compile-only success.",
                "mode": "compile",
                "compile": compile_result,
            }

        code = self._read_file(workspace_path, entry_file)

        if self._looks_like_web_app(code):
            import_result = self.run_import_smoke_test(workspace_path, entry_file)
            return {
                "success": import_result["success"],
                "output": import_result["output"],
                "mode": "import_smoke_test",
                "compile": compile_result,
            }

        try:
            result = subprocess.run(
                ["python", entry_file],
                cwd=workspace_path,
                capture_output=True,
                text=True,
                timeout=10,
            )
            output = (result.stdout or "") + (result.stderr or "")
            return {
                "success": result.returncode == 0,
                "output": output,
                "mode": "script_execution",
                "compile": compile_result,
            }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "output": f"Execution timed out for {entry_file}",
                "mode": "script_execution",
                "compile": compile_result,
            }
        except Exception as exc:
            return {
                "success": False,
                "output": str(exc),
                "mode": "script_execution",
                "compile": compile_result,
            }
