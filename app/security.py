from datetime import datetime, timedelta, timezone
import jwt
from app.config import settings

SECRET_KEY = "temporary-development-secret"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def create_access_token(user_id: int) -> str:
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {
        "sub":str(user_id),
        "iat":now,
        "exp":expire
    }
    return jwt.encode(payload,settings.jwt_secret_key,algorithm=settings.jwt_algorithm)