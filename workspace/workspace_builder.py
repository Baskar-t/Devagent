import os
from pathlib import Path
from app.core.config import WORKSPACE_ROOT

class WorkspaceBuilder:
    def create_workspace(self, run_id: int) -> str:
        root = Path(WORKSPACE_ROOT)
        root.mkdir(parents=True, exist_ok=True)
        workspace_path = root / f"run_{run_id}"
        workspace_path.mkdir(parents=True, exist_ok=True)
        return str(workspace_path)

    def write_files(self, workspace_path: str, files: dict[str, str]) -> None:
        for rel_path, content in files.items():
            target = Path(workspace_path) / rel_path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")

    def write_file(self, workspace_path: str, rel_path: str, content: str) -> str:
        target = Path(workspace_path) / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return str(target)

    def list_files(self, workspace_path: str) -> list[str]:
        out = []
        for root, _, files in os.walk(workspace_path):
            for name in files:
                full = os.path.join(root, name)
                out.append(os.path.relpath(full, workspace_path))
        return sorted(out)

    def file_exists(self, workspace_path: str, rel_path: str) -> bool:
        return (Path(workspace_path) / rel_path).exists()
