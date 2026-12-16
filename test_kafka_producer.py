from kafka_producer import publish_ticket_event


event = {
    "event": "TicketCreated",
    "ticket_id": 102,
    "subject": "Payment failed",
    "description": "My payment did not go through.",
}

publish_ticket_event(event)