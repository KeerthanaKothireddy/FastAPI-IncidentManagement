from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from werkzeug.security import generate_password_hash
from database import get_db

from app.models.user import User
from app.models.team import Team
from app.exceptions import NotFoundError,ConflictError
from app.dependencies import required_roles
from app.schemas.user import UserCreate, UserResponse

router = APIRouter(prefix="/api/users",tags=["Users"])

@router.post("",response_model=UserResponse,status_code=status.HTTP_201_CREATED)
def create_user(user_data: UserCreate,db: Session = Depends(get_db)):
    statement = select(User).where(User.email == str(user_data.email))
    existing_user = db.scalar(statement)
    if existing_user:
        raise ConflictError("User already exists")
    if user_data.team_id is not None:
        team = db.get(Team, user_data.team_id)
        if team is None:
            raise NotFoundError("Team not found")

    password_hash = generate_password_hash(user_data.password)
    user = User(
        name = user_data.name.strip(),
        email = str(user_data.email),
        password_hash=password_hash,
        role=user_data.role.value,
        team_id = user_data.team_id
    )
    try:
        db.add(user)
        db.commit()
        db.refresh(user)
    except Exception:
        db.rollback()
        raise

    return user


@router.get("",response_model=list[UserResponse])
def get_users(db:Session = Depends(get_db),current_user: User = Depends(required_roles("ADMIN"))):
    statement = select(User).order_by(User.name)
    users = db.scalars(statement).all()
    return users

@router.get("/{user_id}",response_model=UserResponse)
def get_user(user_id:int, db:Session = Depends(get_db)):
    user = db.get(User,user_id)
    if user is None:
        raise NotFoundError("User not found")
    return user

