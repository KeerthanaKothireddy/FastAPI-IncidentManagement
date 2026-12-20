from datetime import datetime
from pydantic import BaseModel, ConfigDict,Field
from app.enums import IncidentPriority,IncidentStatus

class IncidentCreate(BaseModel):
    title  : str = Field(min_length=3,max_length=200)
    description :str = Field(min_length=5)
    priority : IncidentPriority = IncidentPriority.MEDIUM


class IncidentResponse(BaseModel):
    id : int
    ticket_number : str
    title : str
    description : str
    priority : IncidentPriority
    status : IncidentStatus
    created_by : int
    assigned_to : int | None
    assigned_team : int | None
    sla_due_at : datetime | None
    resolved_at : datetime | None
    created_at : datetime
    updated_at : datetime
    model_config = ConfigDict(from_attributes=True)


class IncidentAssignment(BaseModel):
    team_id : int
    engineer_id : int

class IncidentStatusUpdate(BaseModel):
    status : IncidentStatus

class IncidentListResponse(BaseModel):
    incidents : list[IncidentResponse]
    page : int
    per_page : int
    total_items : int
    total_pages : int

