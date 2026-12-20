from datetime import timezone, datetime
from sqlalchemy import String, Text, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from database import Base


class Incident(Base):
    __tablename__ = "incidents"
    id            :Mapped[int]  = mapped_column(primary_key=True)
    ticket_number :Mapped[str]  = mapped_column(String(20), unique=True, nullable=False)
    title         :Mapped[str]  = mapped_column(String(200),nullable=False)
    description   :Mapped[str]  = mapped_column(Text,nullable=False)
    priority      :Mapped[str]  = mapped_column(String(20),nullable=False,default="MEDIUM")
    status        :Mapped[str]  = mapped_column(String(30),nullable=False,default="OPEN")
    created_by    :Mapped[int]  = mapped_column(ForeignKey("users.id"),nullable=False)
    assigned_to   :Mapped[int | None] = mapped_column(ForeignKey("users.id"),nullable=True)
    assigned_team :Mapped[int | None] = mapped_column(ForeignKey("teams.id"),nullable=True)
    created_at    :Mapped[datetime]   = mapped_column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc),nullable=False)
    updated_at    :Mapped[datetime]   = mapped_column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc),onupdate=lambda:datetime.now(timezone.utc),nullable=False)
    sla_due_at    :Mapped[datetime | None] = mapped_column(DateTime(timezone=True),nullable=True)
    resolved_at   :Mapped[datetime | None] = mapped_column(DateTime(timezone=True),nullable=True)