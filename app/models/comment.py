from datetime import datetime, timezone
from sqlalchemy import DateTime,ForeignKey,String,Text
from sqlalchemy.orm import Mapped,mapped_column
from database import Base

class Comment(Base):
    __tablename__ = "comments"
    id : Mapped[int] = mapped_column(primary_key=True)
    incident_id : Mapped[int] = mapped_column(ForeignKey("incidents.id"),nullable=False)
    user_id : Mapped[int] = mapped_column(ForeignKey("users.id"),nullable=False)
    message : Mapped[str] = mapped_column(Text,nullable=False)
    comment_type : Mapped[str] = mapped_column(String(20),nullable=False,default="PUBLIC")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc),nullable=False)