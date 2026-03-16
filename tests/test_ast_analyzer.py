from repo.ast_analyzer import ASTAnalyzer

def test_ast_analyzer(tmp_path):
    (tmp_path / "main.py").write_text(
        "from fastapi import FastAPI\napp = FastAPI()\n@app.get('/')\ndef root():\n    return {'ok': True}\n",
        encoding="utf-8",
    )
    result = ASTAnalyzer().analyze_file(str(tmp_path), "main.py")
    assert "root" in result["functions"]
    assert result["routes"][0]["method"] == "GET"
