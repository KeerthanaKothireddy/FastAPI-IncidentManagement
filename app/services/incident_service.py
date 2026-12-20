from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.team import Team
from app.models.incident import Incident
from app.models.audit_log import AuditLog
from app.schemas.incident import IncidentCreate, IncidentAssignment, IncidentStatusUpdate
from app.exceptions import BadRequestError, NotFoundError

SLA_HOURS = {
    "CRITICAL": 2,
    "HIGH" : 4,
    "MEDIUM" : 8,
    "LOW" : 24
}

ALLOWED_STATUS_TRANSITIONS = {
    "OPEN": [ "ASSIGNED" ],
    "ASSIGNED": [ "IN_PROGRESS" ],
    "IN_PROGRESS": [ "ON_HOLD", "RESOLVED"],
    "ON_HOLD": [ "IN_PROGRESS"],
    "RESOLVED": ["CLOSED"],
    "CLOSED" :[]
}

def calculate_sla_due_at(priority:str) -> datetime:
    hours = SLA_HOURS[priority]
    return datetime.now(timezone.utc) + timedelta(hours=hours)

def get_sla_status(incident) -> str | None:

    if incident.sla_due_at is None:
        return None
    now = datetime.now(timezone.utc)
    if incident.resolved_at is not None:
        if incident.resolved_at <= incident.sla_due_at :
            return "MET"
        return "BREACHED"
    if now > incident.sla_due_at:
        return "BREACHED"
    return "ON_TRACK"


def create_incident(db: Session, incident_data:IncidentCreate,current_user:User) -> Incident:
    incident = Incident(
        ticket_number= "TEMP",
        title = incident_data.title.strip(),
        description = incident_data.description.strip(),
        priority = incident_data.priority.value,
        status="OPEN",
        created_by=current_user.id,
        sla_due_at = calculate_sla_due_at(incident_data.priority.value)
    )
    try:
        db.add(incident)
        db.flush()
        incident.ticket_number = f"INC{incident.id:06d}"
        audit_log = AuditLog(
            incident_id = incident.id,
            action="INCIDENT_CREATED",
            old_value=None,
            new_value="OPEN",
            changed_by=current_user.id
        )
        db.add(audit_log)
        db.commit()
        db.refresh(incident)
        return incident
    except Exception:
        db.rollback()
        raise


def assign_incident(db:Session,incident_id : int,assignment:IncidentAssignment,current_user: User) -> Incident:
    incident = db.get(Incident,incident_id)
    if incident is None:
        raise NotFoundError("Incident not found")
    if incident.status != "OPEN":
        raise BadRequestError("Only OPEN incidents can be assigned")

    team = db.get(Team, assignment.team_id)
    if team is None:
        raise NotFoundError("Team not found")

    engineer = db.get(User,assignment.engineer_id)
    if engineer is None:
        raise NotFoundError("Engineer not found")

    if engineer.role != "SUPOORT_ENGINEER":
        raise BadRequestError("Selected user is not a support engineer")

    if engineer.team_id != team.id:
        raise BadRequestError("Engineer does not belong to selected team")

    old_assigned_to = incident.assigned_to
    incident.assigned_team = team.id
    incident.assigned_to = engineer.id
    incident.status = "ASSIGNED"

    audit_log = AuditLog(
        incident_id = incident.id,
        action= "ASSIGNMENT_CHANGED",
        old_value = str(old_assigned_to) if old_assigned_to is not None else None,
        new_value = str(engineer.id),
        changed_by = current_user.id
    )
    #notification = Notification(user_id=engineer.id,message=f"{incident.ticket_number} has been assigned to you")
    try:
        db.add(audit_log)
        #db.add(notification)
        db.commit()
        db.refresh(incident)
        return incident
    except Exception:
        db.rollback()
        raise


def update_incident_status(db:Session,incident_id:int,status_data:IncidentStatusUpdate,current_user:User) -> Incident:
    incident = db.get(Incident,incident_id)
    if incident is None:
        raise NotFoundError("Incident not found")
    current_status = incident.status
    new_status = status_data.status.value
    allowed_statuses = ALLOWED_STATUS_TRANSITIONS.get(current_status,[])
    if new_status not in allowed_statuses:
        raise BadRequestError(f"Cannot change status from {current_status} to {new_status}")
    incident.status = new_status
    if new_status == "RESOLVED":
        incident.resolved_at = datetime.now(timezone.utc)
        #notification = Notification(user_id=incident.created_by,message=f"{incident.ticket_number} has been resolved")
        #db.add(notification)
        audit_log = AuditLog(
            incident_id = incident.id,
            action="STATUS_CHANGED",
            old_value=current_status,
            new_value=new_status,
            changed_by=current_user.id
        )
        db.add(audit_log)
    try:
        db.commit()
        db.refresh()
        return incident
    except Exception:
        db.rollback()
        raise