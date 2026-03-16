from context.graph_query import GraphQuery
from types import SimpleNamespace
from unittest.mock import patch

def test_related_files_for_task():
    q = GraphQuery()
    fake_edges = [SimpleNamespace(relation="edits", to_node_key="file:main.py")]
    with patch("context.graph_query.graph_service.get_edges_from", return_value=fake_edges):
        assert q.related_files_for_task(None, 1, "bootstrap_app") == ["main.py"]
