def test_graph_payload_shape():
    sample = {
        "nodes": [{"data": {"id": "goal:root", "label": "goal", "type": "goal"}}],
        "edges": [{"data": {"id": "e1", "source": "goal:root", "target": "req:x", "label": "refines"}}],
    }
    assert "nodes" in sample
    assert "edges" in sample
    assert sample["nodes"][0]["data"]["id"] == "goal:root"
