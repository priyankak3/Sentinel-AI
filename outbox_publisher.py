import time
from datetime import datetime, timezone

from kafka.errors import KafkaError
from sqlalchemy.exc import SQLAlchemyError

from database import SessionLocal
from kafka_producer import publish_ticket_event
from models import OutboxEvent


POLL_INTERVAL_SECONDS = 5
BATCH_SIZE = 10


def publish_pending_events():
    with SessionLocal() as db:
        try:
            # Begin a transaction and lock the selected rows.
            with db.begin():
                events = (
                    db.query(OutboxEvent)
                    .filter(OutboxEvent.status == "pending")
                    .order_by(OutboxEvent.id)
                    .with_for_update(skip_locked=True)
                    .limit(BATCH_SIZE)
                    .all()
                )

                for event in events:
                    try:
                        publish_ticket_event(event.payload)

                        event.status = "published"
                        event.published_at = datetime.now(timezone.utc)
                        event.last_error = None

                        print(
                            f"Published outbox event {event.id} "
                            f"for ticket {event.aggregate_id}"
                        )

                    except KafkaError as exc:
                        event.attempts += 1
                        event.last_error = str(exc)

                        print(
                            f"Could not publish event {event.id}: {exc}"
                        )

        except SQLAlchemyError as exc:
            print(f"Database error in outbox publisher: {exc}")


def run_publisher():
    print("Sentinel AI Outbox Publisher started.")

    while True:
        publish_pending_events()
        time.sleep(POLL_INTERVAL_SECONDS)


if __name__ == "__main__":
    run_publisher()