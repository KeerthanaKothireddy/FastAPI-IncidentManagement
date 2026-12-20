from pydantic import BaseModel, ConfigDict

class TeamCreate(BaseModel):
    name : str
    description : str | None = None

class TeamResponse(BaseModel):
    id : int
    name : str
    description : str | None = None
    model_config = ConfigDict(from_attributes=True)