from types import SimpleNamespace
from impact_engine.impact_engine import ImpactEngine

def test_impact_engine_returns_expected_sections():
    engine = ImpactEngine()
    repo_summary = {"test_map": {"tests/test_smoke.py": ["app/main.py"]}}
    repo_symbols = [SimpleNamespace(file_path="app/main.py", symbol_name="root", symbol_type="function")]
    graph_edges = [SimpleNamespace(from_node_key="file:app/main.py", relation="exposes", to_node_key="route:GET:/:app/main.py:root")]
    files = [SimpleNamespace(path="app/main.py"), SimpleNamespace(path="README.md")]

    result = engine.analyze(repo_summary, repo_symbols, graph_edges, files)
    assert "changed_files" in result
    assert "affected_symbols" in result
    assert "affected_routes" in result
    assert "tests_to_run" in result
    assert "impact_level" in result
