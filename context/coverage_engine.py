from app.services import graph_service

class CoverageEngine:
    def uncovered_requirements(self, db, run_id: int):
        requirements = graph_service.find_nodes_by_type(db, run_id, "requirement")
        uncovered = []
        for req in requirements:
            edges = graph_service.get_edges_from(db, run_id, req.node_key)
            if not any(e.relation == "planned_as" for e in edges):
                uncovered.append(req.node_key)
        return uncovered
