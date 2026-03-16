from app.db.base import Base
from app.db.session import engine
from app.models import (
    user, project, project_file, run, task, task_attempt, memory_artifact, run_event,
    graph_node, graph_edge, repo_snapshot, repo_symbol
)

Base.metadata.create_all(bind=engine)
print("Database initialized.")
