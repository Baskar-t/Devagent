from agents.template_library import TemplateLibrary

def test_terraform_pack_contains_expected_files():
    files = TemplateLibrary().build_terraform_pack("AWS EC2 Stack", ["ec2_instance"], ["deployment"])
    assert "main.tf" in files
    assert "provider.tf" in files
    assert "variables.tf" in files
    assert "outputs.tf" in files
