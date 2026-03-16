from pathlib import Path

class RepoQualityEngine:
    def analyze(self, workspace_path: str) -> dict:
        root = Path(workspace_path)
        py_files = list(root.rglob("*.py"))
        cobol_files = list(root.rglob("*.cbl")) + list(root.rglob("*.cob"))
        sql_files = list(root.rglob("*.sql"))
        long_files = []
        for path in py_files + cobol_files:
            try:
                if len(path.read_text(encoding="utf-8", errors="ignore").splitlines()) > 120:
                    long_files.append(str(path.relative_to(root)))
            except Exception:
                pass
        return {
            "python_file_count": len(py_files),
            "cobol_file_count": len(cobol_files),
            "sql_file_count": len(sql_files),
            "long_files": long_files,
            "quality_findings": [] if not long_files else ["Some generated source files are large and may need modularization."],
        }
