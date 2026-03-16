class OutputValidator:
    def validate(self, files: dict[str, str]) -> dict:
        issues = []

        if not files:
            issues.append("No files generated.")

        py_files = [p for p in files.keys() if p.endswith(".py")]
        for path in py_files:
            content = files.get(path, "")

            if "```" in content:
                issues.append(f"Markdown fences found in {path}.")

            if "fallback code" in content.lower():
                issues.append(f"Placeholder code found in {path}.")

            if not content.strip() and not path.endswith("__init__.py"):
                issues.append(f"Empty Python file: {path}")

        if any("fastapi" in c.lower() for c in files.values()) and "requirements.txt" not in files:
            issues.append("requirements.txt missing for FastAPI output.")

        return {"valid": len(issues) == 0, "issues": issues}
