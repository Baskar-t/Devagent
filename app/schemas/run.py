from pydantic import BaseModel

class RunStartIn(BaseModel):
    project_id: int
    goal_text: str

class RunView(BaseModel):
    id: int
    status: str
    current_stage: str
