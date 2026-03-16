from agents.test_agent import TestAgent

def test_test_agent_creates_smoke(tmp_path):
    result = TestAgent().generate_and_run(str(tmp_path), {})
    assert result["status"] == "pass"
    assert result["generated_tests"]
