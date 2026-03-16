class RepoSummary:
    def summarize(self, scan_result: dict, analyses: list[dict], routes: list[dict], symbols: list[dict], deps: list[dict], test_map: dict) -> dict:
        important = []
        for candidate in ["main.py", "app/main.py", "app/models.py", "app/auth.py"]:
            if candidate in scan_result.get("python_files", []):
                important.append(candidate)
        if not important:
            important = scan_result.get("python_files", [])[:5]
        return {
            "python_file_count": len(scan_result.get("python_files", [])),
            "test_file_count": len(scan_result.get("test_files", [])),
            "doc_file_count": len(scan_result.get("doc_files", [])),
            "config_file_count": len(scan_result.get("config_files", [])),
            "route_count": len(routes),
            "symbol_count": len(symbols),
            "dependency_edge_count": len(deps),
            "important_files": important,
            "test_map": test_map,
        }
