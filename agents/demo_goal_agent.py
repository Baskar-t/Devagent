class DemoGoalAgent:
    def catalog(self) -> list[dict]:
        return [
            {
                "name": "Python Expense API",
                "goal": "Build a FastAPI service to manage employee expenses with create and list APIs.",
            },
            {
                "name": "COBOL Batch VSAM to DB2",
                "goal": "Build a COBOL batch job to read VSAM customer records and load summarized totals into DB2, with JCL and copybook.",
            },
            {
                "name": "CICS Online Transaction",
                "goal": "Build a CICS COBOL online transaction program with copybook, BMS map, and JCL.",
            },
        ]
