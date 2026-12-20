from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field
from app.enums import CommentType

class CommentCreate(BaseModel):
    message : str = Field(min_length=1, max_length=5000)
    comment_type : CommentType = CommentType.PUBLIC

class CommentResponse(BaseModel):
    id : int
    incident_id : int
    user_id : int
    message : str
    comment_type : CommentType
    created_at : datetime
    model_config = ConfigDict(from_attributes=True)
