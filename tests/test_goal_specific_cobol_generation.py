from agents.template_library import TemplateLibrary

def test_cobol_template_has_jcl_and_sql():
    files = TemplateLibrary().build_cobol_batch_pack("Customer Audit", ["customer_record", "audit_table"], ["batch processing"])
    assert any(path.endswith(".cbl") for path in files.keys())
    assert any(path.endswith(".jcl") for path in files.keys())
    assert any(path.endswith(".sql") for path in files.keys())
