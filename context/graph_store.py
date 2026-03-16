from app.services import graph_service

class GraphStore:
    def add_node(self, db, run_id: int, node_key: str, node_type: str, name: str, metadata: dict | None = None):
        return graph_service.add_node(db, run_id, node_key, node_type, name, metadata)

    def add_edge(self, db, run_id: int, from_node_key: str, to_node_key: str, relation: str, metadata: dict | None = None):
        return graph_service.add_edge(db, run_id, from_node_key, to_node_key, relation, metadata)
