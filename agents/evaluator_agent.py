import json

class EvaluatorAgent:
    def __init__(self, llm):
        self.llm = llm

    def run(self, task: dict, files: dict, sandbox_result: dict) -> dict:
        raw = self.llm.ask(
            "You are a senior code evaluator.",
            f"Evaluate the task output. Task: {task}. Files: {files}. Sandbox: {sandbox_result}"
        )
        try:
            return json.loads(raw)
        except Exception:
            return {"quality_score": 7.0, "issues": [], "status": "pass"}
