from pathlib import Path

class TerraformPlanEngine:
    def summarize(self, workspace_path: str) -> dict:
        root = Path(workspace_path)
        tf_files = [str(p.relative_to(root)) for p in root.rglob("*.tf")]
        resources = []
        for tf in tf_files:
            text = (root / tf).read_text(encoding="utf-8", errors="ignore")
            for line in text.splitlines():
                line = line.strip()
                if line.startswith('resource "'):
                    resources.append(line.replace("{", "").strip())
        return {
            "mode": "plan_style_summary",
            "status": "ready" if tf_files else "empty",
            "files": tf_files,
            "resources": resources,
            "estimated_resource_count": len(resources),
        }
