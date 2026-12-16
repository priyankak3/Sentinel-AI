
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, get_db
from main import app

# Use a separate in-memory database for tests.
TEST_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(
    bind=test_engine,
    autoflush=False,
    autocommit=False,
)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client():
    Base.metadata.create_all(bind=test_engine)
    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)


def test_create_ticket(client):
    response = client.post(
        "/api/v1/tickets",
        json={
            "subject": "Cannot log in",
            "description": "I cannot access my account.",
        },
    )

    assert response.status_code == 201

    data = response.json()
    assert data["subject"] == "Cannot log in"
    assert data["status"] == "open"
    assert isinstance(data["id"], int)


def test_get_existing_ticket(client):
    create_response = client.post(
        "/api/v1/tickets",
        json={
            "subject": "Payment failed",
            "description": "My payment did not go through.",
        },
    )

    ticket_id = create_response.json()["id"]

    response = client.get(f"/api/v1/tickets/{ticket_id}")

    assert response.status_code == 200
    assert response.json()["id"] == ticket_id
    assert response.json()["subject"] == "Payment failed"


def test_get_nonexistent_ticket(client):
    response = client.get("/api/v1/tickets/999999")

    assert response.status_code == 404


def test_reject_invalid_ticket(client):
    response = client.post(
        "/api/v1/tickets",
        json={
            "subject": "",
            "description": "I cannot access my account.",
        },
    )

    assert response.status_code == 422
