class RouteImpactMapper:
    def resolve(self, changed_files: list, graph_edges: list) -> list:
        routes = []
        seen = set()
        changed_keys = {f"file:{f}" for f in changed_files}

        for edge in graph_edges:
            if edge.from_node_key in changed_keys and edge.relation == "exposes":
                route_key = edge.to_node_key
                if route_key.startswith("route:") and route_key not in seen:
                    seen.add(route_key)
                    parts = route_key.split(":", 4)
                    routes.append({
                        "method": parts[1] if len(parts) > 1 else "",
                        "path": parts[2] if len(parts) > 2 else "",
                        "file": parts[3] if len(parts) > 3 else "",
                        "function": parts[4] if len(parts) > 4 else "",
                    })
        return routes
