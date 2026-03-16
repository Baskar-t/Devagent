from pathlib import Path

class WorkspaceContext:
    def summarize(self, workspace_path: str) -> dict:
        root = Path(workspace_path)
        files = []
        summaries = {}

        if not root.exists():
            return {"files": [], "file_summaries": {}}

        for path in root.rglob("*"):
            if path.is_file():
                rel = str(path.relative_to(root))
                files.append(rel)
                try:
                    content = path.read_text(encoding="utf-8")
                except Exception:
                    content = ""
                first_lines = "\n".join(content.splitlines()[:5]).strip()
                summaries[rel] = first_lines[:300]

        return {"files": sorted(files), "file_summaries": summaries}
