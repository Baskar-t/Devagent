from engine.output_validator import OutputValidator

def test_validator_allows_empty_init():
    v = OutputValidator()
    result = v.validate({"app/__init__.py": "", "app/main.py": "print('ok')\n"})
    assert result["valid"] is True

def test_validator_rejects_other_empty_py():
    v = OutputValidator()
    result = v.validate({"app/service.py": ""})
    assert result["valid"] is False
