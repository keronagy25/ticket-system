import json
import os
from kafka import KafkaProducer
import logging

logger = logging.getLogger(__name__)

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")

def get_producer():
    try:
        producer = KafkaProducer(
            bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
            value_serializer=lambda v: json.dumps(v).encode('utf-8')
        )
        return producer
    except Exception as e:
        logger.error(f"Failed to connect to Kafka: {e}")
        return None

def send_event(topic: str, message: dict):
    producer = get_producer()
    if producer:
        try:
            producer.send(topic, message)
            producer.flush()
            logger.info(f"Event sent to topic {topic}: {message}")
        except Exception as e:
            logger.error(f"Failed to send event: {e}")
    else:
        logger.warning("Kafka producer not available, skipping event")
