from agents.platform_classifier_agent import PlatformClassifierAgent

def test_classifier_detects_cloud():
    result = PlatformClassifierAgent().classify("Create terraform code for EC2 creation in AWS")
    assert result["platform"] == "cloud"
    assert "terraform" in result["languages"]
