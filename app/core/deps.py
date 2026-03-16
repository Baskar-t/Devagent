from fastapi import Request, HTTPException
from app.core.security import read_session_token
from app.core.config import SESSION_COOKIE_NAME

def get_current_user_id(request: Request) -> int:
    token = request.cookies.get(SESSION_COOKIE_NAME)
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    data = read_session_token(token)
    return int(data["user_id"])
