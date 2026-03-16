class PlatformClassifierAgent:
    def classify(self, goal_text: str) -> dict:
        text = (goal_text or "").lower()
        flags = {
            "cobol": "cobol" in text,
            "jcl": "jcl" in text,
            "copybook": "copybook" in text or "cpy" in text,
            "db2": "db2" in text or "ddl" in text,
            "vsam": "vsam" in text,
            "cics": "cics" in text or "bms" in text,
            "python": "python" in text or "fastapi" in text or "api" in text,
            "java": "java" in text or "spring" in text,
            "node": "node" in text or "express" in text,
            "terraform": "terraform" in text or ".tf" in text or "ec2" in text or "aws" in text,
            "kubernetes": "kubernetes" in text or "k8s" in text,
            "yaml": "yaml" in text or "pipeline" in text,
            "shell": "shell" in text or "bash" in text,
        }

        if flags["cobol"] or flags["jcl"] or flags["db2"] or flags["vsam"] or flags["cics"]:
            platform = "mainframe"
        elif flags["terraform"] or flags["kubernetes"] or flags["yaml"]:
            platform = "cloud"
        elif flags["python"] or flags["java"] or flags["node"]:
            platform = "web"
        else:
            platform = "mixed"

        languages = []
        if flags["python"] or platform == "web":
            languages.append("python")
        if flags["cobol"] or platform == "mainframe":
            languages.append("cobol")
        if flags["jcl"] or platform == "mainframe":
            languages.append("jcl")
        if flags["db2"]:
            languages.append("sql")
        if flags["copybook"] or flags["vsam"] or flags["cobol"]:
            languages.append("copybook")
        if flags["java"]:
            languages.append("java")
        if flags["node"]:
            languages.append("javascript")
        if flags["terraform"] or platform == "cloud":
            languages.append("terraform")
        if flags["kubernetes"] or flags["yaml"]:
            languages.append("yaml")
        if flags["shell"]:
            languages.append("shell")
        if not languages:
            languages = ["python"]

        artifacts = []
        artifact_map = {
            "python": "python",
            "cobol": "cobol",
            "jcl": "jcl",
            "sql": "sql",
            "copybook": "copybook",
            "java": "java",
            "javascript": "javascript",
            "terraform": "terraform",
            "yaml": "yaml",
            "shell": "shell",
        }
        for lang in languages:
            if lang in artifact_map:
                artifacts.append(artifact_map[lang])
        if "python" in languages:
            artifacts.extend(["requirements", "readme"])
        if "terraform" in languages:
            artifacts.extend(["terraform", "readme"])
        return {"platform": platform, "languages": list(dict.fromkeys(languages)), "artifacts_required": list(dict.fromkeys(artifacts))}
