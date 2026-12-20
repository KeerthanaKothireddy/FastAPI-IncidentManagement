from datetime import datetime
from pydantic import BaseModel, ConfigDict

class AuditLogResponse(BaseModel):
    id : int
    incident_id : int
    action : str
    old_value : str | None
    new_value : str | None
    changed_by : int
    created_at : datetime
    model_config = ConfigDict(from_attributes=True)