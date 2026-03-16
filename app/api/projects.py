from fastapi import APIRouter, Depends, Form, Request, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from fastapi.templating import Jinja2Templates
from app.db.session import get_db
from app.core.deps import get_current_user_id
from app.services.project_service import create_project, list_projects_for_user, get_project
from app.services.run_service import list_runs_for_project
from orchestrator.dev_agent import DevAgent

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

@router.get("/projects", response_class=HTMLResponse)
def projects_page(request: Request, db: Session = Depends(get_db)):
    user_id = get_current_user_id(request)
    projects = list_projects_for_user(db, user_id)
    return templates.TemplateResponse("projects.html", {"request": request, "projects": projects})

@router.get("/projects/new", response_class=HTMLResponse)
def new_project_page(request: Request):
    demo_goals = DevAgent().demo_goal_agent.catalog()
    return templates.TemplateResponse("project_new.html", {"request": request, "demo_goals": demo_goals})

@router.post("/projects/new")
def create_project_post(
    request: Request,
    name: str = Form(...),
    goal: str = Form(""),
    jira_story_text: str = Form(""),
    email_text: str = Form(""),
    github_issue_text: str = Form(""),
    gmail_query: str = Form(""),
    demo_goal: str = Form(""),
    db: Session = Depends(get_db),
):
    user_id = get_current_user_id(request)
    goal = goal or demo_goal
    desc = goal or jira_story_text or email_text or github_issue_text or gmail_query
    project = create_project(db, user_id=user_id, name=name, description=desc)
    agent = DevAgent()
    result = agent.start(
        db=db,
        project_id=project.id,
        goal_text=goal,
        integration_payload={
            "jira_story_text": jira_story_text,
            "email_text": email_text,
            "github_issue_text": github_issue_text,
            "gmail_query": gmail_query,
        },
    )
    return RedirectResponse(url=f"/runs/{result['run_id']}", status_code=303)

@router.get("/projects/{project_id}", response_class=HTMLResponse)
def project_detail(request: Request, project_id: int, db: Session = Depends(get_db)):
    user_id = get_current_user_id(request)
    project = get_project(db, project_id, user_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    from app.services.project_service import list_project_files
    files = list_project_files(db, project_id)
    runs = list_runs_for_project(db, project_id)
    return templates.TemplateResponse("project_detail.html", {"request": request, "project": project, "files": files, "runs": runs})
