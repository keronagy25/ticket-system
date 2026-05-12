from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from prometheus_fastapi_instrumentator import Instrumentator
from database import get_db, engine
import models, schemas, crud
from kafka_producer import send_event
import httpx
import os

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Support Service")

Instrumentator().instrument(app).expose(app)

TICKET_SERVICE_URL = os.getenv("TICKET_SERVICE_URL", "http://ticket-service:8001")

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "support-service"}

@app.post("/responses/", response_model=schemas.Response)
def create_response(response: schemas.ResponseCreate, db: Session = Depends(get_db)):
    db_response = crud.create_response(db=db, response=response)
    send_event("ticket_responded", {
        "ticket_id": db_response.ticket_id,
        "agent_email": db_response.agent_email,
        "response_id": db_response.id
    })
    return db_response

@app.get("/responses/{ticket_id}", response_model=list[schemas.Response])
def get_responses(ticket_id: int, db: Session = Depends(get_db)):
    return crud.get_responses_by_ticket(db, ticket_id=ticket_id)

@app.post("/assign/{ticket_id}")
def assign_ticket(ticket_id: int, agent_email: str, db: Session = Depends(get_db)):
    result = crud.assign_ticket(db, ticket_id=ticket_id, agent_email=agent_email)
    if not result:
        raise HTTPException(status_code=404, detail="Ticket not found")
    try:
        httpx.put(f"{TICKET_SERVICE_URL}/tickets/{ticket_id}", json={"assigned_to": agent_email})
    except Exception as e:
        pass
    send_event("ticket_assigned", {
        "ticket_id": ticket_id,
        "agent_email": agent_email
    })
    return {"message": "Ticket assigned successfully"}

@app.post("/resolve/{ticket_id}")
def resolve_ticket(ticket_id: int, db: Session = Depends(get_db)):
    result = crud.resolve_ticket(db, ticket_id=ticket_id)
    if not result:
        raise HTTPException(status_code=404, detail="Ticket not found")
    try:
        httpx.put(f"{TICKET_SERVICE_URL}/tickets/{ticket_id}", json={"status": "resolved"})
    except Exception as e:
        pass
    send_event("ticket_resolved", {
        "ticket_id": ticket_id
    })
    return {"message": "Ticket resolved successfully"}
