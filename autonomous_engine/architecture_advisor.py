class ArchitectureAdvisor:
    def summarize(self, goal_spec: dict, result_json: dict) -> dict:
        platform = goal_spec.get("platform", "unknown")
        languages = goal_spec.get("languages", [])
        artifacts = goal_spec.get("artifacts_required", [])
        summary = {
            "platform": platform,
            "languages": languages,
            "artifacts": artifacts,
            "style": "autonomous_architecture",
        }

        if platform == "cloud":
            summary.update({
                "compute": "EC2",
                "network": "Default VPC / subnet",
                "security": "Security Group",
                "provisioning": "Terraform",
                "diagram_type": "aws_architecture",
            })
        elif platform == "mainframe":
            summary.update({
                "compute": "z/OS batch / CICS",
                "data": "DB2 / VSAM",
                "execution": "JCL",
                "diagram_type": "mainframe_dependency",
            })
        else:
            summary.update({
                "compute": "FastAPI application runtime",
                "data": "SQLite / service state",
                "interface": "REST API",
                "diagram_type": "web_service",
            })
        return summary
