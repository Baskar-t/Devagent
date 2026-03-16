from agents.clarifier_agent import ClarifierAgent

def test_clarifier_returns_questions():
    result = ClarifierAgent().run("Build a COBOL batch job", {"platform": "mainframe", "features": ["batch processing"]})
    assert "questions" in result
    assert "clarity_score" in result
