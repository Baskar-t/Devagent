import re

class TemplateLibrary:
    def _slug(self, name: str, fallback: str = "generated_app") -> str:
        value = re.sub(r"[^a-zA-Z0-9]+", "_", (name or "").strip()).strip("_").lower()
        return value[:40] or fallback

    def _cobol_name(self, name: str, fallback: str = "GENCOB") -> str:
        value = re.sub(r"[^A-Z0-9]+", "", (name or "").upper())
        return value[:8] or fallback

    def build_python_api_pack(self, product_name: str, entities: list[str], features: list[str]) -> dict:
        main_entity = (entities[0] if entities else "record").lower()
        route_path = "/" + main_entity.replace("_", "-") + "s"
        model_class = "".join(part.capitalize() for part in main_entity.split("_")) or "Record"
        entity_fields = [("name", "str"), ("status", "str"), ("description", "str")]
        if "expense" in main_entity:
            entity_fields = [("employee_id", "str"), ("amount", "float"), ("category", "str")]
        elif "inventory" in main_entity:
            entity_fields = [("sku", "str"), ("quantity", "int"), ("location", "str")]
        elif "order" in main_entity:
            entity_fields = [("order_id", "str"), ("customer_id", "str"), ("total", "float")]
        pyd_fields = "\\n".join([f"    {n}: {t}" for n, t in entity_fields])
        response_dict = ", ".join([f"'{n}': item.{n}" for n, _ in entity_fields])

        return {
            "main.py": (
                "from fastapi import FastAPI\\n"
                "from pydantic import BaseModel\\n"
                "from typing import List\\n\\n"
                f"app = FastAPI(title={product_name!r})\\n\\n"
                f"class {model_class}(BaseModel):\\n{pyd_fields}\\n\\n"
                f"DATA: List[{model_class}] = []\\n\\n"
                "@app.get('/')\\n"
                "def root():\\n"
                f"    return {{'product': {product_name!r}, 'features': {features!r}, 'status': 'ok'}}\\n\\n"
                f"@app.post('{route_path}')\\n"
                f"def create_{main_entity}(item: {model_class}):\\n"
                "    DATA.append(item)\\n"
                f"    return {{'message': 'created', {response_dict}}}\\n\\n"
                f"@app.get('{route_path}')\\n"
                f"def list_{main_entity}s():\\n"
                "    return DATA\\n"
            ),
            "requirements.txt": "fastapi\\nuvicorn\\npydantic\\npytest\\n",
            "README.md": (
                f"# {product_name}\\n\\n"
                "## Overview\\n"
                f"This service implements goal-specific APIs for {main_entity}.\\n\\n"
                "## Run\\n```bash\\nuvicorn main:app --reload\\n```\\n\\n"
                f"## Routes\\n- POST {route_path}\\n- GET {route_path}\\n"
            ),
            "tests/test_api_smoke.py": "def test_smoke_placeholder():\\n    assert True\\n",
        }

    def build_cobol_batch_pack(self, program_name: str, entities: list[str], features: list[str]) -> dict:
        prog = self._cobol_name(program_name, "BATCHPGM")
        domain = (entities[0] if entities else "customer_record").upper().replace("_", "-")
        table = (entities[-1] if entities else "audit_table").upper().replace("_", "_")
        copybook_fields = (
            f"       01  {domain}-RECORD.\\n"
            "           05  RECORD-ID        PIC X(10).\\n"
            "           05  RECORD-NAME      PIC X(30).\\n"
            "           05  RECORD-AMOUNT    PIC 9(07)V99.\\n"
        )
        return {
            f"src/{prog}.cbl": (
                "       IDENTIFICATION DIVISION.\\n"
                f"       PROGRAM-ID. {prog}.\\n"
                "       DATA DIVISION.\\n"
                f"{copybook_fields}"
                "       PROCEDURE DIVISION.\\n"
                f"           DISPLAY 'SUMMARY LOAD READY FOR DB2 TABLE {table}'\\n"
                "           GOBACK.\\n"
            ),
            f"copybooks/{prog}.cpy": copybook_fields,
            f"jcl/{prog}.jcl": f"//{prog}JOB  JOB (ACCT),'DEVAGENT'\\n//STEP1 EXEC PGM={prog}\\n",
            f"db2/{prog}.sql": f"CREATE TABLE {table}_SUMMARY ( RECORD_ID VARCHAR(10), RECORD_NAME VARCHAR(30), TOTAL_AMOUNT DECIMAL(9,2) );\\n",
            "docs/runbook.md": f"# {prog} Runbook\\n",
        }

    def build_mainframe_online_pack(self, program_name: str, entities: list[str], features: list[str]) -> dict:
        prog = self._cobol_name(program_name, "CICSPGM")
        screen_name = prog[:6] + "M"
        return {
            f"src/{prog}.cbl": f"       IDENTIFICATION DIVISION.\\n       PROGRAM-ID. {prog}.\\n       PROCEDURE DIVISION.\\n           DISPLAY 'CICS TRANSACTION'.\\n           GOBACK.\\n",
            f"copybooks/{prog}.cpy": "       01  SCREEN-DATA PIC X(80).\\n",
            f"bms/{screen_name}.bms": "DFHMSD TYPE=MAP,MODE=INOUT,LANG=COBOL\\n",
            f"jcl/{prog}.jcl": f"//{prog}JOB JOB (ACCT),'DEVAGENT'\\n",
            "docs/runbook.md": f"# {prog} Online Runbook\\n",
        }

    def build_terraform_pack(self, product_name: str, entities: list[str], features: list[str]) -> dict:
        slug = self._slug(product_name, "ec2_stack")
        resource_prefix = slug.replace("_", "-")
        instance_name = f"{resource_prefix}-ec2"
        sg_name = f"{resource_prefix}-sg"

        network_tf = (
            'resource "aws_default_vpc" "default" {}\\n\\n'
            'resource "aws_default_subnet" "default_az1" {\\n'
            '  availability_zone = "${var.aws_region}a"\\n'
            '}\\n'
        )

        security_group_tf = (
            'resource "aws_security_group" "ec2_sg" {\\n'
            f'  name        = "{sg_name}"\\n'
            '  description = "DevAgent EC2 security group"\\n'
            '  vpc_id      = aws_default_vpc.default.id\\n\\n'
            '  ingress {\\n'
            '    from_port   = 22\\n'
            '    to_port     = 22\\n'
            '    protocol    = "tcp"\\n'
            '    cidr_blocks = var.allowed_ssh_cidrs\\n'
            '  }\\n\\n'
            '  ingress {\\n'
            '    from_port   = 80\\n'
            '    to_port     = 80\\n'
            '    protocol    = "tcp"\\n'
            '    cidr_blocks = var.allowed_http_cidrs\\n'
            '  }\\n\\n'
            '  egress {\\n'
            '    from_port   = 0\\n'
            '    to_port     = 0\\n'
            '    protocol    = "-1"\\n'
            '    cidr_blocks = ["0.0.0.0/0"]\\n'
            '  }\\n\\n'
            '  tags = {\\n'
            f'    Name = "{sg_name}"\\n'
            '  }\\n'
            '}\\n'
        )

        main_tf = (
            'resource "aws_instance" "ec2" {\\n'
            '  ami                         = var.ami_id\\n'
            '  instance_type               = var.instance_type\\n'
            '  subnet_id                   = aws_default_subnet.default_az1.id\\n'
            '  vpc_security_group_ids      = [aws_security_group.ec2_sg.id]\\n'
            '  associate_public_ip_address = true\\n\\n'
            '  tags = {\\n'
            f'    Name        = "{instance_name}"\\n'
            '    Environment = var.environment\\n'
            '    ManagedBy   = "DevAgent"\\n'
            '  }\\n'
            '}\\n'
        )

        variables_tf = (
            'variable "aws_region" {\\n  type = string\\n  default = "us-east-1"\\n}\\n\\n'
            'variable "environment" {\\n  type = string\\n  default = "dev"\\n}\\n\\n'
            'variable "ami_id" {\\n  type = string\\n  default = "ami-12345678"\\n}\\n\\n'
            'variable "instance_type" {\\n  type = string\\n  default = "t2.micro"\\n}\\n\\n'
            'variable "allowed_ssh_cidrs" {\\n  type = list(string)\\n  default = ["0.0.0.0/0"]\\n}\\n\\n'
            'variable "allowed_http_cidrs" {\\n  type = list(string)\\n  default = ["0.0.0.0/0"]\\n}\\n'
        )

        outputs_tf = (
            'output "instance_id" {\\n  value = aws_instance.ec2.id\\n}\\n\\n'
            'output "public_ip" {\\n  value = aws_instance.ec2.public_ip\\n}\\n\\n'
            'output "security_group_id" {\\n  value = aws_security_group.ec2_sg.id\\n}\\n'
        )

        provider_tf = (
            'terraform {\\n'
            '  required_version = ">= 1.3.0"\\n'
            '  required_providers {\\n'
            '    aws = {\\n'
            '      source  = "hashicorp/aws"\\n'
            '      version = "~> 5.0"\\n'
            '    }\\n'
            '  }\\n'
            '}\\n\\n'
            'provider "aws" {\\n'
            '  region = var.aws_region\\n'
            '}\\n'
        )

        readme = (
            f"# {product_name}\\n\\n"
            "This Terraform stack provisions an AWS EC2 instance, security group, and supporting default network resources.\\n\\n"
            "## Files\\n"
            "- provider.tf\\n"
            "- network.tf\\n"
            "- security_group.tf\\n"
            "- main.tf\\n"
            "- variables.tf\\n"
            "- outputs.tf\\n"
            "- terraform.tfvars.example\\n\\n"
            "## Usage\\n"
            "```bash\\n"
            "terraform init\\n"
            "terraform fmt\\n"
            "terraform validate\\n"
            "terraform plan -var-file=terraform.tfvars.example\\n"
            "```\\n"
        )

        return {
            "provider.tf": provider_tf,
            "network.tf": network_tf,
            "security_group.tf": security_group_tf,
            "main.tf": main_tf,
            "variables.tf": variables_tf,
            "outputs.tf": outputs_tf,
            "terraform.tfvars.example": (
                'aws_region = "us-east-1"\\n'
                'environment = "dev"\\n'
                'ami_id = "ami-12345678"\\n'
                'instance_type = "t2.micro"\\n'
                'allowed_ssh_cidrs = ["0.0.0.0/0"]\\n'
                'allowed_http_cidrs = ["0.0.0.0/0"]\\n'
            ),
            "README.md": readme,
        }
