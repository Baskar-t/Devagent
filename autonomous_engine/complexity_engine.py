from pathlib import Path

class ComplexityEngine:
    def analyze(self, workspace_path: str) -> dict:
        root = Path(workspace_path)
        function_count = 0
        class_count = 0
        for path in root.rglob("*.py"):
            text = path.read_text(encoding="utf-8", errors="ignore")
            function_count += text.count("\ndef ")
            class_count += text.count("\nclass ")
        return {"function_count": function_count, "class_count": class_count, "complexity_level": "low" if function_count < 10 else ("medium" if function_count < 25 else "high")}
