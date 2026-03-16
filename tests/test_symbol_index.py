from repo.symbol_index import SymbolIndex

def test_symbol_index():
    analyses = [{"file": "app/main.py", "functions": ["root"], "classes": ["AppService"]}]
    symbols = SymbolIndex().build(analyses)
    names = {s["symbol_name"] for s in symbols}
    assert "root" in names
    assert "AppService" in names
