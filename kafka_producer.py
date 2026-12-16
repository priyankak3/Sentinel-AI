import json

from kafka import KafkaProducer

from kafka_config import (
    KAFKA_BOOTSTRAP_SERVERS,
    KAFKA_TICKET_TOPIC,
)


def publish_ticket_event(event: dict):
    producer = KafkaProducer(
        bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
        value_serializer=lambda value: json.dumps(value).encode("utf-8"),
        key_serializer=lambda key: str(key).encode("utf-8"),
        acks="all",
        retries=5,
    )

    try:
        future = producer.send(
            KAFKA_TICKET_TOPIC,
            key=event["ticket_id"],
            value=event,
        )

        metadata = future.get(timeout=10)

        print(
            f"Event published successfully: "
            f"topic={metadata.topic}, "
            f"partition={metadata.partition}, "
            f"offset={metadata.offset}"
        )

    finally:
        producer.close()