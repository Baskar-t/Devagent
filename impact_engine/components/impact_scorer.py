class ImpactScorer:
    def score(self, changed_files: list, affected_symbols: list, affected_routes: list, tests_to_run: list) -> dict:
        score = 0
        reasons = []

        if len(changed_files) >= 4:
            score += 3
            reasons.append("Multiple files changed.")
        elif len(changed_files) >= 2:
            score += 2
            reasons.append("More than one file changed.")
        elif changed_files:
            score += 1

        if len(affected_symbols) >= 4:
            score += 2
            reasons.append("Several symbols are affected.")
        elif affected_symbols:
            score += 1

        if affected_routes:
            score += 2
            reasons.append("API routes are affected.")

        if len(tests_to_run) >= 4:
            score += 2
            reasons.append("Broad validation surface detected.")

        if score >= 6:
            level = "HIGH"
        elif score >= 3:
            level = "MEDIUM"
        else:
            level = "LOW"

        return {
            "impact_level": level,
            "impact_score": score,
            "impact_reasons": reasons or ["Localized change footprint."],
        }
