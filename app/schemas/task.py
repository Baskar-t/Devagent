from pydantic import BaseModel

class PlannedTaskIn(BaseModel):
    task_key: str
    title: str
    description: str
    depends_on: list[str] = []
    priority: int = 1
    sequence_no: int = 1
