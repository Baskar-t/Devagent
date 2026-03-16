from pathlib import Path

class RefactorAgent:
    def analyze(self, workspace_path: str) -> dict:
        root = Path(workspace_path)
        python_files = [p for p in root.rglob("*.py") if p.is_file()]

        duplicate_import_files = []
        long_file_candidates = []

        for path in python_files:
            text = path.read_text(encoding="utf-8", errors="ignore")
            lines = text.splitlines()
            if len(lines) > 40:
                long_file_candidates.append(str(path.relative_to(root)))
            imports = [ln for ln in lines if ln.startswith("import ") or ln.startswith("from ")]
            if len(imports) > 6:
                duplicate_import_files.append(str(path.relative_to(root)))

        suggestions = []
        if long_file_candidates:
            suggestions.append("Consider splitting long Python files into smaller modules.")
        if duplicate_import_files:
            suggestions.append("Review import-heavy files for consolidation or service extraction.")
        if not suggestions:
            suggestions.append("Current generated project is small; no refactor required yet.")

        return {
            "long_file_candidates": long_file_candidates,
            "import_heavy_files": duplicate_import_files,
            "suggestions": suggestions,
        }
