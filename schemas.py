from pydantic import BaseModel
from datetime import datetime
from uuid import UUID

class ScanOut(BaseModel):
    id: UUID
    image_url: str
    scan_type: str
    name: str
    created_at: datetime

    class Config:
        from_attributes = True