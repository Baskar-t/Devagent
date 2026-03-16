class ClarifierAgent:
    def run(self, goal_text: str, goal_spec: dict) -> dict:
        text = (goal_text or "").lower()
        questions = []

        if goal_spec.get("platform") == "mainframe":
            if "vsam" not in text and "file" not in text:
                questions.append("What is the input source format for the batch flow?")
            if "db2" not in text and "sql" not in text:
                questions.append("Should the program load or query DB2?")
        else:
            if "auth" in goal_spec.get("features", []) and "role" not in text:
                questions.append("What user roles should be supported?")
            if "report" in text and "csv" not in text and "pdf" not in text:
                questions.append("What export format is expected for reports?")

        if not questions:
            questions.append("Requirements look sufficiently specific for an autonomous first pass.")

        return {
            "questions": questions[:5],
            "clarity_score": 0.85 if len(questions) == 1 and questions[0].startswith("Requirements look") else 0.6,
        }
