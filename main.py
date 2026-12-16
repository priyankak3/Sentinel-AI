
from fastapi import Depends, FastAPI, HTTPException, status
from kafka.errors import KafkaError
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from database import get_db
from kafka_producer import publish_ticket_event
from models import OutboxEvent, Ticket, TicketClassification
from schemas import TicketCreate, TicketResponse, TicketClassificationResponse

app = FastAPI(title="Sentinel AI")


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post(
    "/api/v1/tickets",
    response_model=TicketResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_ticket(
    ticket_data: TicketCreate,
    db: Session = Depends(get_db),
):

    # Step 1: Save the ticket in PostgreSQL.
    try:
        ticket = Ticket(
                subject=ticket_data.subject,
                description=ticket_data.description,
                remarks=ticket_data.remarks
            )
        db.add(ticket)
        # Assign the ticket ID before creating its event.
        db.flush()
        # Create the corresponding outbox event.
        event = OutboxEvent(
            event_type="TicketCreated",
            aggregate_id=ticket.id,
            payload={
                "event": "TicketCreated",
                "ticket_id": ticket.id,
                "subject": ticket.subject,
            },
            status="pending",
        )

        db.add(event)

        # Save BOTH records in one transaction.
        db.commit()
        db.refresh(ticket)

        return ticket

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not save the ticket.",
        )

@app.get(
    "/api/v1/tickets/{ticket_id}",
    response_model=TicketResponse,
)
def get_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.get(Ticket, ticket_id)

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found.",
        )

    return ticket

@app.get(
    "/api/v1/tickets/{ticket_id}/classification",
    response_model=TicketClassificationResponse,
)
def get_ticket_classification(
    ticket_id: int,
    db: Session = Depends(get_db),
):
    # First check whether the ticket exists.
    ticket = db.get(Ticket, ticket_id)

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found.",
        )

    # Retrieve its classification.
    classification = (
        db.query(TicketClassification)
        .filter(TicketClassification.ticket_id == ticket_id)
        .first()
    )

    if classification is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket has not been classified yet.",
        )

    return classification