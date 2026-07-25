from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey
from datetime import datetime
from app.database import Base

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, index=True, nullable=True)
    action = Column(String, nullable=False)
    actor = Column(String, default="System / Officer")
    details = Column(Text, nullable=True)
    icon = Column(String, default="info")
    timestamp = Column(DateTime, default=datetime.utcnow)
