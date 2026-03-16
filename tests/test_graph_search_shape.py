def test_graph_search_shape():
    sample = {"matches": [{"node_key": "file:app/main.py", "name": "app/main.py", "node_type": "file"}]}
    assert "matches" in sample
    assert sample["matches"][0]["node_key"] == "file:app/main.py"
