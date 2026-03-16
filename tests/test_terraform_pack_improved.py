from agents.template_library import TemplateLibrary

def test_terraform_pack_improved():
    files = TemplateLibrary().build_terraform_pack("AWS EC2 Stack", ["ec2_instance", "vpc"], ["deployment"])
    assert "provider.tf" in files
    assert "network.tf" in files
    assert "security_group.tf" in files
    assert "main.tf" in files
    assert "outputs.tf" in files
