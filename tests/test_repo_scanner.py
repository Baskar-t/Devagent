from repo.repo_scanner import RepoScanner

def test_repo_scanner(tmp_path):
    (tmp_path / "app").mkdir()
    (tmp_path / "app" / "main.py").write_text("print('x')\n", encoding="utf-8")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_main.py").write_text("def test_x():\n    assert True\n", encoding="utf-8")
    result = RepoScanner().scan(str(tmp_path))
    assert "app/main.py" in result["python_files"]
    assert "tests/test_main.py" in result["test_files"]
