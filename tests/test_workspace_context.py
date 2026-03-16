from workspace.workspace_context import WorkspaceContext
from pathlib import Path

def test_workspace_context(tmp_path):
    (tmp_path / "main.py").write_text("print('hi')\n", encoding="utf-8")
    ctx = WorkspaceContext().summarize(str(tmp_path))
    assert "main.py" in ctx["files"]
