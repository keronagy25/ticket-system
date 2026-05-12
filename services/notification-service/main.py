from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator
from kafka_consumer import start_consumer_thread
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Notification Service")

# Instrument for metrics
Instrumentator().instrument(app).expose(app)

@app.on_event("startup")
async def startup_event():
    logger.info("Starting Notification Service...")
    start_consumer_thread()
    logger.info("Notification Service startup complete")

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "notification-service"}

@app.get("/")
def root():
    return {"service": "Notification Service", "status": "running", "message": "Kafka notifications active"}
