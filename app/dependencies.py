import jwt
from fastapi import Depends
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from database import get_db
from app.exceptions import UnauthorizedError,ForbiddenError
from app.models.user import User
from app.config import settings
bearer_scheme = HTTPBearer()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme), db: Session = Depends(get_db)) -> User:
    token = credentials.credentials
    try:
        payload = jwt.decode(token,settings.jwt_secret_key,algorithms=[settings.jwt_algorithm])
        user_id = payload.get("sub")
        if user_id is None:
            raise UnauthorizedError("Invalid Token")
    except jwt.InvalidTokenError:
        raise UnauthorizedError("Invalid or expired Token")

    user = db.get(User, int(user_id))
    if user is None:
        raise UnauthorizedError("User no longer exists")

    return user

def required_roles(*allowed_roles):
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise ForbiddenError("You are not authorized to perform this action")
        return current_user
    return role_checker