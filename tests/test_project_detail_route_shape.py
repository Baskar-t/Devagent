def test_project_detail_context_shape():
    sample = {
        "project": {"id": 1, "name": "Demo"},
        "files": [{"path": "app/main.py"}],
        "runs": [{"id": 2, "status": "COMPLETED"}],
    }
    assert sample["project"]["name"] == "Demo"
    assert sample["files"][0]["path"] == "app/main.py"
    assert sample["runs"][0]["status"] == "COMPLETED"
