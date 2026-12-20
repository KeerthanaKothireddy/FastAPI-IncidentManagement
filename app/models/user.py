from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base

if TYPE_CHECKING:
    from app.models.team import Team


class User(Base):
    __tablename__ = "users"
    id           : Mapped[int] = mapped_column(primary_key=True)
    name         : Mapped[str] = mapped_column(String(100),nullable=False)
    email        : Mapped[str] = mapped_column(String(120),unique=True,nullable=False,index=True)
    password_hash: Mapped[str] = mapped_column(String(255),nullable=False)
    role         : Mapped[str] = mapped_column(String(50),nullable=False)
    team_id      : Mapped[int | None] = mapped_column(ForeignKey("teams.id"),nullable=True)
    team         : Mapped[Team | None] = relationship(back_populates="users")