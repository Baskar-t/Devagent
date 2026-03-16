from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from fastapi.templating import Jinja2Templates
from app.db.session import get_db
from app.services.auth_service import create_user, get_user_by_email, authenticate_user
from app.core.security import create_session_token, generate_csrf_token
from app.core.config import SESSION_COOKIE_NAME

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

@router.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request, "error": None, "csrf_token": generate_csrf_token()})

@router.post("/register")
def register(request: Request, email: str = Form(...), password: str = Form(...), csrf_token: str = Form(...), db: Session = Depends(get_db)):
    if get_user_by_email(db, email):
        return templates.TemplateResponse("register.html", {"request": request, "error": "Email already exists", "csrf_token": generate_csrf_token()})
    user = create_user(db, email, password)
    token = create_session_token(user.id)
    response = RedirectResponse("/projects", status_code=302)
    response.set_cookie(SESSION_COOKIE_NAME, token, httponly=True, samesite="lax")
    return response

@router.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "error": None, "csrf_token": generate_csrf_token()})

@router.post("/login")
def login(request: Request, email: str = Form(...), password: str = Form(...), csrf_token: str = Form(...), db: Session = Depends(get_db)):
    user = authenticate_user(db, email, password)
    if not user:
        return templates.TemplateResponse("login.html", {"request": request, "error": "Invalid credentials", "csrf_token": generate_csrf_token()})
    token = create_session_token(user.id)
    response = RedirectResponse("/projects", status_code=302)
    response.set_cookie(SESSION_COOKIE_NAME, token, httponly=True, samesite="lax")
    return response

@router.get("/logout")
def logout():
    response = RedirectResponse("/", status_code=302)
    response.delete_cookie(SESSION_COOKIE_NAME)
    return response
