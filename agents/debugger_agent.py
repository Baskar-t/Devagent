import json

def extract_json_text(text: str) -> str:
    text = (text or "").strip()
    if text.startswith("```json"):
        text = text[len("```json"):].strip()
    elif text.startswith("```"):
        text = text[len("```"):].strip()
    if text.endswith("```"):
        text = text[:-3].strip()
    return text

class DebuggerAgent:
    def __init__(self, llm):
        self.llm = llm

    def run(self, task: dict, files: dict, error_output: str) -> dict:
        raw = self.llm.ask(
            "You are a senior debugging engineer. Return valid JSON only.",
            f'''
Fix the code for this failed task.

Task:
{json.dumps(task, indent=2)}

Files:
{json.dumps(files, indent=2)}

Error:
{error_output}

Return JSON exactly like this:

{{
  "files": {{
    "main.py": "fixed content"
  }},
  "summary": "what was fixed"
}}
'''
        )
        try:
            return json.loads(extract_json_text(raw))
        except Exception:
            return {"files": files, "summary": "Fallback debugger output"}
