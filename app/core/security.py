import secrets
from passlib.context import CryptContext
from itsdangerous import URLSafeSerializer
from app.core.config import SECRET_KEY

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")
serializer = URLSafeSerializer(SECRET_KEY, salt="session")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(password: str, password_hash: str) -> bool:
    return pwd_context.verify(password, password_hash)

def create_session_token(user_id: int) -> str:
    return serializer.dumps({"user_id": user_id})

def read_session_token(token: str):
    return serializer.loads(token)

def generate_csrf_token() -> str:
    return secrets.token_urlsafe(24)
