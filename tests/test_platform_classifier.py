from agents.platform_classifier_agent import PlatformClassifierAgent

def test_classifier_detects_mainframe():
    result = PlatformClassifierAgent().classify("Build a COBOL batch job with JCL and DB2")
    assert result["platform"] == "mainframe"
    assert "cobol" in result["languages"]
