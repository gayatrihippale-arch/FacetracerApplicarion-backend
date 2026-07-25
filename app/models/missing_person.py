from sqlalchemy import Column, Integer, String, DateTime, Text
from datetime import datetime
from app.database import Base

class MissingPerson(Base):
    __tablename__ = "missing_persons"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String, nullable=False)
    last_seen_location = Column(String, nullable=False)
    contact_number = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    face_encoding = Column(Text, nullable=True)  # Comma-separated or JSON string of vector values
    image_url = Column(String, nullable=True)
    registered_at = Column(DateTime, default=datetime.utcnow)
    priority = Column(String, default="Medium")  # High, Medium, Low
    risk_score = Column(Integer, default=50)  # 0 to 100
    status = Column(String, default="Active")  # Active, Under Investigation, Verified, Closed
    city = Column(String, default="Pune")
    face_count = Column(Integer, default=1)
    qr_code = Column(String, nullable=True)