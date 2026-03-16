from agents.template_library import TemplateLibrary

def test_template_library_builds_cobol():
    files = TemplateLibrary().build_cobol_batch_pack("Customer Audit")
    assert any(path.endswith(".cbl") for path in files.keys())
    assert any(path.endswith(".jcl") for path in files.keys())
