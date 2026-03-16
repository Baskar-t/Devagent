from agents.template_library import TemplateLibrary

def test_python_template_uses_entity_route():
    files = TemplateLibrary().build_python_api_pack("Expense Service", ["expense"], ["expense tracking"])
    assert "main.py" in files
    assert "/expenses" in files["main.py"]
