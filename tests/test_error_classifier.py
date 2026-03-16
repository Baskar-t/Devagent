from engine.error_classifier import ErrorClassifier

def test_classify_import_error():
    c = ErrorClassifier()
    assert c.classify({"output": "ModuleNotFoundError: No module named 'x'"}) == "import_error"

def test_classify_timeout():
    c = ErrorClassifier()
    assert c.classify({"output": "Execution timed out for main.py"}) == "timeout"
