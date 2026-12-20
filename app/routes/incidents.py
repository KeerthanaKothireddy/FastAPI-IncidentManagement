from sqlalchemy import select,func
from sqlalchemy.orm import Session
from fastapi import APIRouter,Depends,status,Query,BackgroundTasks
import logging
from math import ceil

from app.schemas.incident import (IncidentStatusUpdate,IncidentAssignment,
                                  IncidentCreate,IncidentResponse, IncidentListResponse)
from app.schemas.audit_log import AuditLogResponse
from app.schemas.comment import CommentCreate, CommentResponse
from app.models.incident import Incident
from app.models.user import User
from app.models.comment import Comment
from app.models.audit_log import AuditLog
from app.dependencies import get_current_user, required_roles
from app.exceptions import NotFoundError,ForbiddenError
from app.services import incident_service
from app.enums import IncidentStatus, IncidentPriority
from database import get_db

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/incidents",tags=["incidents"])

@router.post("",response_model=IncidentResponse,status_code=status.HTTP_201_CREATED)
def create_incident(incident_data:IncidentCreate, db: Session= Depends(get_db),current_user:User = Depends(get_current_user)):
    return incident_service.create_incident(
        db=db,
        incident_data=incident_data,
        current_user=current_user
    )

@router.get("",response_model=IncidentListResponse)
def get_incident(
    status_filter : IncidentStatus | None = Query(default=None,alias="status"),
    priority : IncidentPriority | None = Query(default=None),
    page: int = Query(default=1,ge=1),
    per_page : int = Query(default=10,ge=1,le=100),
    db:Session = Depends(get_db),
    current_user :User = Depends(get_current_user)
):
    statement = select(Incident)
    if current_user.role == "EMPLOYEE":
        statement = statement.where(Incident.created_at == current_user.id)
    elif current_user.role not in ["SUPPORT_ENGINEER","ADMIN"]:
        raise ForbiddenError("You are not authorized to view incidents")

    if status_filter is not None:
        statement = statement.where(Incident.status == status_filter.value)
    if priority is not None:
        statement = statement.where(Incident.priority == priority.value)

    statement = statement.order_by(Incident.created_at.desc())
    count_statement = select(func.count()).select_from(statement.subquery())
    total_items = db.scalar(count_statement) or 0
    total_pages = ceil(total_items / per_page) if total_items else 0
    offset = (page-1) * per_page
    statement = statement.offset(offset).limit(per_page)
    incidents = db.scalars(statement).all()
    return {
        "incidents":incidents,
        "page":page,
        "per_page":per_page,
        "total_items":total_items,
        "total_pages":total_pages
    }


@router.get("/{incident_id}",response_model=IncidentResponse)
def get_incident(incident_id:int,db:Session=Depends(get_db),current_user:User = Depends(get_current_user)):
    incident = db.get(Incident,incident_id)
    if incident is None:
        raise NotFoundError("Incident not found")
    if current_user.role == "EMPLOYEE" and incident.created_by != current_user.id:
        logger.warning("User %s attempted unauthorized access to incident %s",current_user.id,incident.id)
        raise ForbiddenError("You are not authorized to view this incident")
    if current_user.role not in ["EMPLOYEE","SUPPORT_ENGINEER","ADMIN"]:
        raise ForbiddenError("You are not authorized to view incidents")
    return incident

@router.patch("/{incident_id}/assign",response_model=IncidentResponse)
def assign_incident(incident_id:int, assignment:IncidentAssignment,db:Session=Depends(get_db),current_user:User=Depends(required_roles("SUPPORT_ENGINEER","ADMIN"))):
    return incident_service.assign_incident(
        db=db,
        incident_id=incident_id,
        assignment=assignment,
        current_user=current_user
    )


@router.patch("/{incident_id}/status",response_model=IncidentResponse)
def update_incident_status(incident_id:int,status_data:IncidentStatusUpdate,db:Session=Depends(get_db),current_user:User = Depends(required_roles("SUPPORT_ENGINEER","ADMIN"))):
    incident = incident_service.update_incident_status(
        db=db,
        incident_id=incident_id,
        status_data=status_data,
        current_user=current_user
    )
    if incident.status == "RESOLVED":
        creator = db.get(User,incident.created_by)
    return incident


@router.post("/{incident_id}/comments",response_model=CommentResponse,status_code=status.HTTP_201_CREATED)
def add_comments(incident_id:int,comment_data:CommentCreate,db:Session=Depends(get_db),current_user:User = Depends(get_current_user)):
    incident = db.get(Incident,incident_id)
    if incident is None:
        raise NotFoundError("Incident Not Found")

    if current_user.role == "EMPLOYEE" and incident.created_by != current_user.id:
        raise ForbiddenError("You cannot comment on this incident")

    if comment_data.comment_type.value == "INTERNAL" and current_user.role not in ["SUPPORT_ENGINEER","ADMIN"]:
        raise ForbiddenError("Only Support engineers and admins can add internal work notes")

    comment = Comment(
        incident_id=incident.id,
        user_id=current_user.id,
        message=comment_data.message.strip(),
        comment_type=comment_data.comment_type.value
    )

    try:
        db.add(comment)
        db.commit()
        db.refresh(comment)

    except Exception:
        db.rollback()
        raise

    return comment


@router.get("/{incident_id}/comments",response_model=list[CommentResponse])
def get_comments(incident_id:int, db:Session = Depends(get_db),current_user:User = Depends(get_current_user)):
    incident = db.get(Incident,incident_id)
    if incident is None:
        raise NotFoundError("Incident not found")

    if current_user.role == "EMPLOYEE" and incident.created_by != current_user.id:
        raise ForbiddenError("You cannot view this incident")

    statement = select(Comment).where(Comment.incident_id == incident.id)
    if current_user.role == "EMPLOYEE":
        statement = statement.where(Comment.incident_id == incident_id)

    statement = statement.order_by(Comment.created_at.desc())
    comments = db.scalars(statement).all()
    return comments


@router.get("/{incident_id}/history",response_model=list[AuditLogResponse])
def get_incident_history(incident_id:int,db:Session=Depends(get_db),current_user:User = Depends(get_current_user)):
    incident = db.get(Incident,incident_id)
    if incident is None:
        raise NotFoundError("Incident not found")

    if current_user.role == "EMPLOYEE" and incident.created_by != current_user.id:
        raise ForbiddenError("You cannot view this incident history")

    statement = select(AuditLog).where(AuditLog.incident_id == incident.id).order_by(AuditLog.created_at.desc())
    audit_logs = db.scalars(statement).all()
    return audit_logs