from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class ResponseCreate(BaseModel):
    ticket_id: int
    agent_email: str
    message: str

class Response(BaseModel):
    id: int
    ticket_id: int
    agent_email: str
    message: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class AssignmentCreate(BaseModel):
    ticket_id: int
    agent_email: str

class Assignment(BaseModel):
    id: int
    ticket_id: int
    agent_email: str
    status: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
