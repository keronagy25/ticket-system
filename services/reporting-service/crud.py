from sqlalchemy.orm import Session
from sqlalchemy import func
import models

def get_ticket_summary(db: Session):
    total = db.query(models.TicketReport).count()
    open_tickets = db.query(models.TicketReport).filter(models.TicketReport.status == "open").count()
    resolved = db.query(models.TicketReport).filter(models.TicketReport.status == "resolved").count()
    return {"total": total, "open": open_tickets, "resolved": resolved}

def get_tickets_by_status(db: Session):
    results = db.query(models.TicketReport.status, func.count(models.TicketReport.id)).group_by(models.TicketReport.status).all()
    return [{"status": r[0], "count": r[1]} for r in results]

def get_tickets_by_priority(db: Session):
    results = db.query(models.TicketReport.priority, func.count(models.TicketReport.id)).group_by(models.TicketReport.priority).all()
    return [{"priority": r[0], "count": r[1]} for r in results]

def get_response_times(db: Session):
    results = db.query(models.TicketReport).filter(models.TicketReport.resolved_at != None).all()
    times = []
    for r in results:
        if r.resolved_at and r.created_at:
            diff = (r.resolved_at - r.created_at).total_seconds() / 3600
            times.append({"ticket_id": r.ticket_id, "hours_to_resolve": round(diff, 2)})
    return times

def get_daily_tickets(db: Session):
    results = db.query(func.date(models.TicketReport.created_at), func.count(models.TicketReport.id)).group_by(func.date(models.TicketReport.created_at)).all()
    return [{"date": str(r[0]), "count": r[1]} for r in results]
