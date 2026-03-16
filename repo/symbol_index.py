class SymbolIndex:
    def build(self, analyses: list[dict]) -> list[dict]:
        symbols = []
        for item in analyses:
            file_path = item["file"]
            for fn in item.get("functions", []):
                symbols.append({"file_path": file_path, "symbol_name": fn, "symbol_type": "function", "metadata": {}})
            for cls in item.get("classes", []):
                symbols.append({"file_path": file_path, "symbol_name": cls, "symbol_type": "class", "metadata": {}})
        return symbols
