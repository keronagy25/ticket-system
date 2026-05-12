import json
import os
from kafka import KafkaConsumer
import logging
import threading
import time

logger = logging.getLogger(__name__)

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")

def send_notification(event_type: str, data: dict):
    customer_email = data.get("customer_email", "unknown")
    ticket_id = data.get("ticket_id", "unknown")
    agent_email = data.get("agent_email", "unknown")

    if event_type == "ticket_created":
        logger.info(f"📧 NOTIFICATION: Ticket #{ticket_id} created. Confirmation sent to {customer_email}")
    elif event_type == "ticket_assigned":
        logger.info(f"📧 NOTIFICATION: Ticket #{ticket_id} assigned to agent {agent_email}")
    elif event_type == "ticket_responded":
        logger.info(f"📧 NOTIFICATION: New response on Ticket #{ticket_id}. Notifying {customer_email}")
    elif event_type == "ticket_resolved":
        logger.info(f"📧 NOTIFICATION: Ticket #{ticket_id} has been resolved!")
    elif event_type == "ticket_updated":
        logger.info(f"📧 NOTIFICATION: Ticket #{ticket_id} has been updated.")

def start_consumer():
    max_retries = 10
    retry_delay = 5
    
    for attempt in range(max_retries):
        try:
            logger.info(f"Attempting to connect to Kafka at {KAFKA_BOOTSTRAP_SERVERS} (attempt {attempt+1}/{max_retries})...")
            consumer = KafkaConsumer(
                "ticket_created",
                "ticket_assigned",
                "ticket_responded",
                "ticket_resolved",
                "ticket_updated",
                bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
                value_deserializer=lambda v: json.loads(v.decode('utf-8')),
                group_id="notification-service",
                auto_offset_reset='earliest',
                enable_auto_commit=True,
                request_timeout_ms=30000,
                session_timeout_ms=10000
            )
            logger.info("✅ Notification consumer started successfully! Listening for events...")
            for message in consumer:
                send_notification(message.topic, message.value)
            break
        except Exception as e:
            logger.error(f"❌ Kafka consumer error (attempt {attempt+1}): {e}")
            if attempt < max_retries - 1:
                logger.info(f"Retrying in {retry_delay} seconds...")
                time.sleep(retry_delay)
            else:
                logger.error("Failed to connect to Kafka after all retries")

def start_consumer_thread():
    thread = threading.Thread(target=start_consumer, daemon=True)
    thread.start()
    logger.info("Consumer thread started")
