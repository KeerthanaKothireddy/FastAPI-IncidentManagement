from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from werkzeug.security import check_password_hash
from database import get_db
from app.models.user import User
from app.schemas.auth import LoginRequest, TokenResponse
from app.schemas.user import UserResponse
from app.dependencies import get_current_user
from app.exceptions import UnauthorizedError
from app.security import create_access_token

router = APIRouter(prefix="/api/auth",tags=["Authentication"])

@router.post("/login",response_model=TokenResponse)
def login(login_data:LoginRequest, db: Session = Depends(get_db)):
    statement = select(User).where(User.email == str(login_data.email))
    user = db.scalar(statement)
    if user is None:
        raise UnauthorizedError("Invalid email or password")

    password_valid = check_password_hash(user.password_hash,login_data.password)
    if not password_valid:
        raise UnauthorizedError("Invalid email or password")

    access_token = create_access_token(user.id)
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


@router.get("/me",response_model=UserResponse)
def get_me(current_user :User = Depends(get_current_user)):
    return current_user