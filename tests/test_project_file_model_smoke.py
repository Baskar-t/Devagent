from app.models.project_file import ProjectFile

def test_project_file_model_has_tablename():
    assert ProjectFile.__tablename__ == "project_files"
