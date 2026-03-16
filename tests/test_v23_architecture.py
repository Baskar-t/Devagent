from autonomous_engine.architecture_advisor import ArchitectureAdvisor
from autonomous_engine.terraform_plan_engine import TerraformPlanEngine

def test_architecture_advisor_cloud():
    result = ArchitectureAdvisor().summarize({"platform": "cloud", "languages": ["terraform"], "artifacts_required": ["terraform"]}, {})
    assert result["diagram_type"] == "aws_architecture"

def test_terraform_plan_engine_shape(tmp_path):
    (tmp_path / "main.tf").write_text('resource "aws_instance" "ec2" {}\n', encoding="utf-8")
    result = TerraformPlanEngine().summarize(str(tmp_path))
    assert result["estimated_resource_count"] >= 1
