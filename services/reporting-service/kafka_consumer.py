import json
import os
from kafka import KafkaConsumer
from database import SessionLocal
import models
import logging
import threading
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")

def process_message(message: dict, topic: str):
    db = SessionLocal()
    try:
        logger.info(f"Processing message on topic {topic}: {message}")
        if topic == "ticket_created":
            report = models.TicketReport(
                ticket_id=message.get("ticket_id"),
                status="open",
                priority=message.get("priority", "medium"),
                customer_email=message.get("customer_email", ""),
            )
            db.add(report)
            db.commit()
            logger.info(f"Added ticket {message.get('ticket_id')} to reports")
        elif topic == "ticket_resolved":
            from sqlalchemy.sql import func
            report = db.query(models.TicketReport).filter(
                models.TicketReport.ticket_id == message.get("ticket_id")
            ).first()
            if report:
                report.status = "resolved"
                report.resolved_at = func.now()
                db.commit()
                logger.info(f"Updated ticket {message.get('ticket_id')} to resolved")
    except Exception as e:
        logger.error(f"Error processing message: {e}")
    finally:
        db.close()

def start_consumer():
    while True:
        try:
            logger.info(f"Connecting to Kafka at {KAFKA_BOOTSTRAP_SERVERS}")
            consumer = KafkaConsumer(
                "ticket_created", "ticket_resolved",
                bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
                value_deserializer=lambda v: json.loads(v.decode('utf-8')),
                group_id="reporting-service",
                auto_offset_reset="earliest"
            )
            logger.info("Kafka consumer connected successfully!")
            for message in consumer:
                process_message(message.value, message.topic)
        except Exception as e:
            logger.error(f"Kafka consumer error: {e}. Retrying in 5 seconds...")
            time.sleep(5)

def start_consumer_thread():
    thread = threading.Thread(target=start_consumer, daemon=True)
    thread.start()
    logger.info("Kafka consumer thread started!")
