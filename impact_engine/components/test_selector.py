class TestSelector:
    def select(self, repo_summary: dict, changed_files: list, affected_routes: list) -> list:
        tests = ["compile_check", "import_smoke_test"]

        test_map = repo_summary.get("test_map", {}) or {}
        for test_file, related in test_map.items():
            if any(rel in changed_files for rel in related):
                tests.append(test_file)

        if affected_routes:
            tests.append("api_smoke_tests")

        return list(dict.fromkeys(tests))
