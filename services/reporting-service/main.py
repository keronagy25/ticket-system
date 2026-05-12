from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from prometheus_fastapi_instrumentator import Instrumentator
from database import get_db, engine
import models, schemas, crud
from kafka_consumer import start_consumer_thread

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Reporting Service")

Instrumentator().instrument(app).expose(app)

@app.on_event("startup")
async def startup_event():
    start_consumer_thread()

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "reporting-service"}

@app.get("/reports/summary")
def get_summary(db: Session = Depends(get_db)):
    return crud.get_ticket_summary(db)

@app.get("/reports/by-status")
def get_by_status(db: Session = Depends(get_db)):
    return crud.get_tickets_by_status(db)

@app.get("/reports/by-priority")
def get_by_priority(db: Session = Depends(get_db)):
    return crud.get_tickets_by_priority(db)

@app.get("/reports/response-times")
def get_response_times(db: Session = Depends(get_db)):
    return crud.get_response_times(db)

@app.get("/reports/daily")
def get_daily_report(db: Session = Depends(get_db)):
    return crud.get_daily_tickets(db)
