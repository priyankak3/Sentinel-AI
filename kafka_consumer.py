import json

from kafka import KafkaConsumer

# from classifier import classify_ticket
from classifier_service import classify_ticket
from database import SessionLocal
from kafka_config import KAFKA_BOOTSTRAP_SERVERS, KAFKA_TICKET_TOPIC
from models import Ticket, TicketClassification


CONSUMER_GROUP_ID = "sentinel-ticket-processors"


def process_ticket_event(event: dict):
    event_type = event.get("event")
    ticket_id = event.get("ticket_id")

    if event_type != "TicketCreated":
        raise ValueError(f"Unsupported event type: {event_type}")

    if ticket_id is None:
        raise ValueError("Event does not contain a ticket_id")

    with SessionLocal() as db:
        # Look up the original ticket.
        ticket = db.get(Ticket, ticket_id)

        if ticket is None:
            raise ValueError(f"Ticket {ticket_id} does not exist")

        # Avoid duplicate classification if the event is redelivered.
        existing = (
            db.query(TicketClassification)
            .filter(TicketClassification.ticket_id == ticket_id)
            .first()
        )

        if existing is not None:
            print(f"Ticket #{ticket_id} is already classified.")
            return

        print(f"[Consumer] Classifying ticket #{ticket.id}: {ticket.subject}",flush=True,)

        # Run the classification engine.
        result = classify_ticket(
            subject=ticket.subject,
            description=ticket.description,
        )

        classification = TicketClassification(
            ticket_id=ticket.id,
            category=result["category"],
            priority=result["priority"],
            reason=result["reason"],
            classification_method=result["classification_method"],
        )

        db.add(classification)
        db.commit()

        print(
            f"Ticket #{ticket.id} classified: "
            f"category={result['category']}, "
            f"priority={result['priority']}"
        )


def run_consumer():
    consumer = KafkaConsumer(
        KAFKA_TICKET_TOPIC,
        bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
        group_id=CONSUMER_GROUP_ID,
        value_deserializer=lambda value: json.loads(value.decode("utf-8")),
        auto_offset_reset="latest",
        enable_auto_commit=False,
    )

    try:
        while not consumer.assignment():
            consumer.poll(timeout_ms=1000)

        print(
            f"Consumer started. Assigned partitions: "
            f"{consumer.assignment()}"
        )

        for message in consumer:
            print(
                f"Received event: topic={message.topic}, "
                f"partition={message.partition}, "
                f"offset={message.offset}"
            )

            process_ticket_event(message.value)

            # Commit only after database processing succeeds.
            consumer.commit()

            print("Event processed and offset committed.")

    except Exception as exc:
        print(f"Consumer stopped due to processing error: {exc}")
        raise

    finally:
        consumer.close()


if __name__ == "__main__":
    run_consumer()