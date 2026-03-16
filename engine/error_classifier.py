class ErrorClassifier:
    def classify(self, sandbox_result: dict) -> str:
        output = (sandbox_result or {}).get("output", "") or ""
        low = output.lower()

        if "syntaxerror" in low:
            return "syntax_error"
        if "modulenotfounderror" in low or "no module named" in low or "importerror" in low:
            return "import_error"
        if "timed out" in low:
            return "timeout"
        if "compile" in (sandbox_result or {}).get("mode", "") and "success" in str((sandbox_result or {}).get("compile", {})).lower():
            return "compile_issue"
        if output.strip():
            return "runtime_error"
        return "unknown_error"
