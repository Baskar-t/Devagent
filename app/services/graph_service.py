import json
from sqlalchemy.orm import Session
from app.models.graph_node import GraphNode
from app.models.graph_edge import GraphEdge

def add_node(db: Session, run_id: int, node_key: str, node_type: str, name: str, metadata: dict | None = None):
    row = db.query(GraphNode).filter(GraphNode.run_id == run_id, GraphNode.node_key == node_key).first()
    if row:
        row.node_type = node_type
        row.name = name
        row.metadata_json = json.dumps(metadata or {}, indent=2)
    else:
        row = GraphNode(run_id=run_id, node_key=node_key, node_type=node_type, name=name, metadata_json=json.dumps(metadata or {}, indent=2))
        db.add(row)
    db.commit()
    db.refresh(row)
    return row

def add_edge(db: Session, run_id: int, from_node_key: str, to_node_key: str, relation: str, metadata: dict | None = None):
    row = GraphEdge(run_id=run_id, from_node_key=from_node_key, to_node_key=to_node_key, relation=relation, metadata_json=json.dumps(metadata or {}, indent=2))
    db.add(row)
    db.commit()
    db.refresh(row)
    return row

def get_all_nodes(db: Session, run_id: int):
    return db.query(GraphNode).filter(GraphNode.run_id == run_id).order_by(GraphNode.id.asc()).all()

def get_all_edges(db: Session, run_id: int):
    return db.query(GraphEdge).filter(GraphEdge.run_id == run_id).order_by(GraphEdge.id.asc()).all()

def get_edges_from(db: Session, run_id: int, from_node_key: str):
    return db.query(GraphEdge).filter(GraphEdge.run_id == run_id, GraphEdge.from_node_key == from_node_key).all()

def find_nodes_by_type(db: Session, run_id: int, node_type: str):
    return db.query(GraphNode).filter(GraphNode.run_id == run_id, GraphNode.node_type == node_type).all()
