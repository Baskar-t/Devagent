from agents.coder_agent import extract_json_text

def test_extract_json_text():
    raw = '```json\n{"files": {"main.py": "print(1)"}, "summary": "ok"}\n```'
    cleaned = extract_json_text(raw)
    assert cleaned.startswith("{")
    assert cleaned.endswith("}")
