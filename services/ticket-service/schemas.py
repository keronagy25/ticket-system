from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional

class TicketCreate(BaseModel):
    title: str
    description: str
    priority: str = "medium"
    customer_email: str

class TicketUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    assigned_to: Optional[str] = None

class Ticket(BaseModel):
    id: int
    title: str
    description: str
    status: str
    priority: str
    customer_email: str
    assigned_to: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
