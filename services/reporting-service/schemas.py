from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class TicketReportBase(BaseModel):
    ticket_id: int
    status: str
    priority: str
    customer_email: str
    assigned_to: Optional[str] = None

class TicketReport(TicketReportBase):
    id: int
    created_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None

    class Config:
        from_attributes = True
