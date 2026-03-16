class RouteMapper:
    def build(self, analyses: list[dict]) -> list[dict]:
        routes = []
        for item in analyses:
            for route in item.get("routes", []):
                routes.append({
                    "file": item["file"],
                    "function": route.get("function", ""),
                    "method": route.get("method", ""),
                    "path": route.get("path", ""),
                })
        return routes
