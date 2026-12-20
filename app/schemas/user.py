from pydantic import BaseModel, ConfigDict, EmailStr, Field
from app.enums import UserRole

class UserCreate(BaseModel):
    name : str = Field(min_length=2,max_length=100)
    email : EmailStr
    password : str = Field(min_length=2, max_length=100)
    role : UserRole
    team_id : int | None = None

class UserResponse(BaseModel):
    id : int
    name : str
    email : EmailStr
    role : str
    team_id : int | None = None
    model_config = ConfigDict(from_attributes=True)