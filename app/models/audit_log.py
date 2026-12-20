from datetime import datetime, timezone
from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column
from database import Base

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id           :Mapped[int]   = mapped_column(primary_key=True)
    incident_id  :Mapped[int]   = mapped_column(ForeignKey("incidents.id"),nullable=False)
    action       :Mapped[str]   = mapped_column(String(50),nullable=False)
    old_value    :Mapped[str | None] = mapped_column(String(255),nullable=True)
    new_value    :Mapped[str | None] = mapped_column(String(255),nullable=True)
    changed_by   :Mapped[int]   = mapped_column(ForeignKey("users.id"),nullable=False)
    created_at   :Mapped[datetime] = mapped_column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc),nullable=False)