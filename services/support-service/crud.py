from sqlalchemy.orm import Session
import models, schemas

def create_response(db: Session, response: schemas.ResponseCreate):
    db_response = models.Response(
        ticket_id=response.ticket_id,
        agent_email=response.agent_email,
        message=response.message
    )
    db.add(db_response)
    db.commit()
    db.refresh(db_response)
    return db_response

def get_responses_by_ticket(db: Session, ticket_id: int):
    return db.query(models.Response).filter(models.Response.ticket_id == ticket_id).all()

def assign_ticket(db: Session, ticket_id: int, agent_email: str):
    db_assignment = models.Assignment(
        ticket_id=ticket_id,
        agent_email=agent_email,
        status="assigned"
    )
    db.add(db_assignment)
    db.commit()
    db.refresh(db_assignment)
    return db_assignment

def resolve_ticket(db: Session, ticket_id: int):
    db_assignment = db.query(models.Assignment).filter(
        models.Assignment.ticket_id == ticket_id
    ).first()
    if db_assignment is None:
        return None
    db_assignment.status = "resolved"
    db.commit()
    db.refresh(db_assignment)
    return db_assignment
