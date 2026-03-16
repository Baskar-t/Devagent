from autonomous_engine.repo_quality_engine import RepoQualityEngine

def test_repo_quality_engine_shape(tmp_path):
    (tmp_path / "main.py").write_text("print('ok')\n", encoding="utf-8")
    result = RepoQualityEngine().analyze(str(tmp_path))
    assert "python_file_count" in result
    assert "quality_findings" in result
