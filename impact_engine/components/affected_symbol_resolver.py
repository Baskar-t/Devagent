class AffectedSymbolResolver:
    def resolve(self, changed_files: list, repo_symbols: list) -> list:
        affected = []
        seen = set()
        for symbol in repo_symbols:
            if symbol.file_path in changed_files:
                key = f"{symbol.symbol_name}:{symbol.file_path}"
                if key not in seen:
                    seen.add(key)
                    affected.append({
                        "symbol_name": symbol.symbol_name,
                        "symbol_type": symbol.symbol_type,
                        "file_path": symbol.file_path,
                    })
        return affected
