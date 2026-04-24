from sqlalchemy import Column, String, DateTime, Text
from sqlalchemy.dialects.postgresql import UUID
from database import Base
import uuid
from datetime import datetime

class ScanHistory(Base):
    __tablename__ = "scan_history"

    id          = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id     = Column(String, nullable=False, index=True)  # Auth0 sub
    image_url   = Column(Text, nullable=False)
    scan_type   = Column(String(20), nullable=False)          # plant / disease / garden
    name        = Column(String(200), nullable=False)         # identified plant/disease name
    created_at  = Column(DateTime, default=datetime.utcnow)