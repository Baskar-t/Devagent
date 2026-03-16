from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.api import web, auth, projects, runs, graph
from app.db.base import Base
from app.db.session import engine
from app.core.middleware import RateLimitMiddleware

Base.metadata.create_all(bind=engine)

app = FastAPI(title="DevAgent v18 Enterprise Automation")
app.add_middleware(RateLimitMiddleware)

static_dir = Path("app/static")
templates_dir = Path("app/templates")
static_dir.mkdir(parents=True, exist_ok=True)
templates_dir.mkdir(parents=True, exist_ok=True)

app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

app.include_router(web.router)
app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(runs.router)
app.include_router(graph.router)
