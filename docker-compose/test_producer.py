from kafka import KafkaProducer
import json
import time

producer = KafkaProducer(
    bootstrap_servers='localhost:9092',
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

# Send test messages
for i in range(10):
    message = {'id': i, 'message': f'Test message {i}'}
    producer.send('test-topic', value=message)
    print(f'Sent: {message}')
    time.sleep(1)

producer.flush()
print("All messages sent!")
