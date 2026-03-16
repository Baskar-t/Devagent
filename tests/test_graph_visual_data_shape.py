def test_graph_visual_data_shape():
    data = {
        "nodes": [{"id": "n1", "label": "Node 1", "type": "file"}],
        "edges": [{"source": "n1", "target": "n1", "type": "contains"}],
    }
    assert len(data["nodes"]) == 1
    assert len(data["edges"]) == 1
