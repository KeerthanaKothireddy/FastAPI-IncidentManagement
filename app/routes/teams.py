from fastapi import APIRouter,Depends, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from database import get_db
from app.models.team import Team
from app.schemas.team import TeamCreate, TeamResponse
from app.exceptions import ConflictError, NotFoundError

router = APIRouter(prefix="/api/teams",tags=["Teams"])

@router.post("",response_model=TeamResponse,status_code=status.HTTP_201_CREATED)
def create_team(team_data:TeamCreate, db:Session = Depends(get_db)):
    statement = select(Team).where(Team.name == team_data.name)
    existing_team = db.scalar(statement)
    if existing_team:
        raise ConflictError("Team already exists")

    team = Team(name=team_data.name,description=team_data.description)
    db.add(team)
    try:
        db.commit()
        db.refresh(team)
    except Exception:
        db.rollback()
        raise

    return team

@router.get("",response_model=list[TeamResponse])
def get_teams(db:Session = Depends(get_db)):
    statement = select(Team).order_by(Team.name)
    teams = db.scalars(statement).all()
    return teams

@router.get("/{team_id}",response_model=TeamResponse)
def get_team(team_id:int, db:Session = Depends(get_db)):
    team = db.get(Team,team_id)
    if team is None:
        raise NotFoundError("Team not found")
    return team