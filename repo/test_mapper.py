from pathlib import Path

class TestMapper:
    def build(self, scan_result: dict) -> dict:
        mapping = {}
        tests = scan_result.get("test_files", [])
        py_files = scan_result.get("python_files", [])
        for test_file in tests:
            stem = Path(test_file).stem.replace("test_", "")
            related = [p for p in py_files if stem and stem in Path(p).stem]
            mapping[test_file] = related
        return mapping
