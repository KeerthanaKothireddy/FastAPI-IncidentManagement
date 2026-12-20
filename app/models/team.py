from typing import TYPE_CHECKING
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base

if TYPE_CHECKING:
    from app.models.user import User

class Team(Base):
    __tablename__ = "teams"
    id          : Mapped[int]  = mapped_column(primary_key=True)
    name        : Mapped[str]  = mapped_column(String(100),unique=True,nullable=False)
    description : Mapped[str | None] = mapped_column(String(255),nullable=True)
    users       : Mapped[list["User"]] = relationship(back_populates="team")

