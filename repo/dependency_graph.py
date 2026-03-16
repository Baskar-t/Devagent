class DependencyGraph:
    def build(self, analyses: list[dict]) -> list[dict]:
        edges = []
        for item in analyses:
            for imp in item.get("imports", []):
                edges.append({"from_file": item["file"], "to_import": imp})
        return edges
