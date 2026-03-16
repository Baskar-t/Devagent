class ChangeCollector:
    def collect(self, files: list) -> list:
        out = []
        seen = set()
        for f in files:
            path = getattr(f, "path", None) or str(f)
            if path not in seen:
                seen.add(path)
                out.append(path)
        return sorted(out)
