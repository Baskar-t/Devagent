from pathlib import Path

class RepoScanner:
    def scan(self, workspace_path: str) -> dict:
        root = Path(workspace_path)
        out = {
            "python_files": [],
            "test_files": [],
            "doc_files": [],
            "config_files": [],
            "other_files": [],
        }
        if not root.exists():
            return out

        for path in root.rglob("*"):
            if not path.is_file():
                continue
            rel = str(path.relative_to(root))
            if rel.endswith(".py"):
                if rel.startswith("tests/") or rel.startswith("test_") or "/test_" in rel:
                    out["test_files"].append(rel)
                else:
                    out["python_files"].append(rel)
            elif rel.lower().endswith(".md"):
                out["doc_files"].append(rel)
            elif rel in {"requirements.txt", "pyproject.toml", "setup.py", ".env"} or rel.endswith((".yml", ".yaml", ".toml", ".ini", ".cfg")):
                out["config_files"].append(rel)
            else:
                out["other_files"].append(rel)

        for k in out:
            out[k] = sorted(out[k])
        return out
