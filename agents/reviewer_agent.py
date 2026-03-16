class ReviewerAgent:
    def __init__(self, llm):
        self.llm = llm

    def run(self, run_summary: dict) -> str:
        return self.llm.ask("You are a senior technical reviewer.", f"Provide a final review summary for this run: {run_summary}")
