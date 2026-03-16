class PlannerAgent:
    def __init__(self, llm):
        self.llm = llm

    def run(self, goal_spec: dict) -> dict:
        tasks = []
        seq = 1
        platform = goal_spec.get("platform", "web")
        artifacts = goal_spec.get("artifacts_required", ["python"])

        if platform == "cloud":
            tasks.append({
                "task_key": "create_provider_tf",
                "task_type": "terraform",
                "artifact_type": "terraform",
                "title": "Create provider configuration",
                "description": "Create Terraform provider file.",
                "depends_on": [],
                "priority": 1,
                "sequence_no": seq,
            }); seq += 1

            tasks.append({
                "task_key": "create_main_tf",
                "task_type": "terraform",
                "artifact_type": "terraform",
                "title": "Create infrastructure resources",
                "description": "Create Terraform main resources.",
                "depends_on": ["create_provider_tf"],
                "priority": 2,
                "sequence_no": seq,
            }); seq += 1

            tasks.append({
                "task_key": "create_variables_tf",
                "task_type": "terraform",
                "artifact_type": "terraform",
                "title": "Create Terraform variables",
                "description": "Create variables and defaults.",
                "depends_on": ["create_provider_tf"],
                "priority": 3,
                "sequence_no": seq,
            }); seq += 1

            tasks.append({
                "task_key": "create_outputs_tf",
                "task_type": "terraform",
                "artifact_type": "terraform",
                "title": "Create Terraform outputs",
                "description": "Create outputs for created resources.",
                "depends_on": ["create_main_tf"],
                "priority": 4,
                "sequence_no": seq,
            }); seq += 1

            tasks.append({
                "task_key": "create_docs",
                "task_type": "docs",
                "artifact_type": "docs",
                "title": "Create IaC README",
                "description": "Write Terraform usage documentation.",
                "depends_on": ["create_provider_tf", "create_main_tf", "create_variables_tf", "create_outputs_tf"],
                "priority": 5,
                "sequence_no": seq,
            })
            return {"tasks": tasks}

        if platform == "mainframe":
            if "copybook" in artifacts:
                tasks.append({
                    "task_key": "create_copybook",
                    "task_type": "copybook",
                    "artifact_type": "copybook",
                    "title": "Create copybook",
                    "description": "Create a copybook for shared record definitions.",
                    "depends_on": [],
                    "priority": 1,
                    "sequence_no": seq,
                }); seq += 1
            if "cobol" in artifacts:
                tasks.append({
                    "task_key": "create_cobol_program",
                    "task_type": "cobol",
                    "artifact_type": "cobol",
                    "title": "Create COBOL program",
                    "description": "Create main COBOL program.",
                    "depends_on": ['create_copybook'] if any(t['task_key']=='create_copybook' for t in tasks) else [],
                    "priority": 2,
                    "sequence_no": seq,
                }); seq += 1
            if "jcl" in artifacts:
                tasks.append({
                    "task_key": "create_jcl",
                    "task_type": "jcl",
                    "artifact_type": "jcl",
                    "title": "Create JCL job",
                    "description": "Create compile/run JCL.",
                    "depends_on": ['create_cobol_program'] if any(t['task_key']=='create_cobol_program' for t in tasks) else [],
                    "priority": 3,
                    "sequence_no": seq,
                }); seq += 1
            if "sql" in artifacts:
                tasks.append({
                    "task_key": "create_sql",
                    "task_type": "sql",
                    "artifact_type": "sql",
                    "title": "Create DB2 DDL",
                    "description": "Create DB2 table or schema scripts.",
                    "depends_on": [],
                    "priority": 4,
                    "sequence_no": seq,
                }); seq += 1
            tasks.append({
                "task_key": "create_docs",
                "task_type": "docs",
                "artifact_type": "docs",
                "title": "Create runbook and docs",
                "description": "Create documentation and runbook.",
                "depends_on": [t["task_key"] for t in tasks],
                "priority": 5,
                "sequence_no": seq,
            })
            return {"tasks": tasks}

        tasks.append({
            'task_key': 'bootstrap_app',
            'task_type': 'bootstrap',
            'artifact_type': 'python',
            'title': 'Bootstrap application',
            'description': 'Create main entrypoint and base files.',
            'depends_on': [],
            'priority': 1,
            'sequence_no': seq,
        }); seq += 1
        if 'auth' in goal_spec.get('features', []):
            tasks.append({
                'task_key': 'create_auth',
                'task_type': 'auth',
                'artifact_type': 'python',
                'title': 'Create authentication helpers',
                'description': f"Support roles: {', '.join(goal_spec.get('roles', []))}",
                'depends_on': ['bootstrap_app'],
                'priority': 2,
                'sequence_no': seq,
            }); seq += 1
        if goal_spec.get('entities'):
            tasks.append({
                'task_key': 'create_models',
                'task_type': 'model',
                'artifact_type': 'python',
                'title': 'Create domain models',
                'description': f"Create models for: {', '.join(goal_spec.get('entities', []))}",
                'depends_on': ['bootstrap_app'],
                'priority': 3,
                'sequence_no': seq,
            }); seq += 1
        tasks.append({
            'task_key': 'create_api',
            'task_type': 'api',
            'artifact_type': 'python',
            'title': 'Create API routes',
            'description': f"Implement routes for: {', '.join(goal_spec.get('features', []))}",
            'depends_on': ['bootstrap_app'] + ([t['task_key'] for t in tasks if t['task_type'] in {'auth','model'}]),
            'priority': 4,
            'sequence_no': seq,
        }); seq += 1
        tasks.append({
            'task_key': 'create_dependencies',
            'task_type': 'dependency',
            'artifact_type': 'requirements',
            'title': 'Create dependency file',
            'description': 'Write requirements file.',
            'depends_on': ['bootstrap_app'],
            'priority': 5,
            'sequence_no': seq,
        }); seq += 1
        tasks.append({
            'task_key': 'create_docs',
            'task_type': 'docs',
            'artifact_type': 'docs',
            'title': 'Create project README',
            'description': 'Write README with run instructions.',
            'depends_on': ['create_api', 'create_dependencies'],
            'priority': 6,
            'sequence_no': seq,
        }); seq += 1
        tasks.append({
            'task_key': 'create_tests',
            'task_type': 'test',
            'artifact_type': 'python',
            'title': 'Create smoke tests',
            'description': 'Add lightweight tests.',
            'depends_on': ['create_api'],
            'priority': 7,
            'sequence_no': seq,
        })
        return {"tasks": tasks}
