import ast
from pathlib import Path

class ASTAnalyzer:
    def analyze_file(self, workspace_path: str, rel_path: str) -> dict:
        path = Path(workspace_path) / rel_path
        result = {
            "file": rel_path,
            "imports": [],
            "functions": [],
            "classes": [],
            "routes": [],
        }
        try:
            source = path.read_text(encoding="utf-8")
            tree = ast.parse(source)
        except Exception as exc:
            result["parse_error"] = str(exc)
            return result

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for n in node.names:
                    result["imports"].append(n.name)
            elif isinstance(node, ast.ImportFrom):
                result["imports"].append(node.module or "")
            elif isinstance(node, ast.FunctionDef):
                result["functions"].append(node.name)
                for dec in node.decorator_list:
                    route_info = self._parse_route_decorator(dec)
                    if route_info:
                        result["routes"].append({**route_info, "function": node.name})
            elif isinstance(node, ast.ClassDef):
                result["classes"].append(node.name)

        result["imports"] = sorted(set([i for i in result["imports"] if i]))
        result["functions"] = sorted(set(result["functions"]))
        result["classes"] = sorted(set(result["classes"]))
        return result

    def _parse_route_decorator(self, dec):
        if not isinstance(dec, ast.Call):
            return None
        if not isinstance(dec.func, ast.Attribute):
            return None
        method = dec.func.attr.upper()
        if method not in {"GET", "POST", "PUT", "DELETE", "PATCH"}:
            return None
        if not dec.args:
            return {"method": method, "path": "/"}
        first = dec.args[0]
        if isinstance(first, ast.Constant) and isinstance(first.value, str):
            return {"method": method, "path": first.value}
        return {"method": method, "path": "/"}
