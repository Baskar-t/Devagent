from agents.template_library import TemplateLibrary

def test_stabilized_terraform_pack():
    files = TemplateLibrary().build_terraform_pack("AWS EC2 Stack", ["ec2_instance"], ["deployment"])
    assert "provider.tf" in files
    assert "main.tf" in files
    assert "variables.tf" in files
    assert "outputs.tf" in files
    assert "terraform.tfvars.example" in files
