# Sentinel AI

Sentinel AI is an event-driven customer support ticket classification and knowledge retrieval service. It provides a FastAPI API for creating and querying tickets, uses PostgreSQL with pgvector for transactional data and semantic search, and uses Kafka for asynchronous event processing.

## Features

- REST API for ticket creation and retrieval
- Rule-based ticket classification
- Optional Groq/OpenAI-compatible LLM classification
- Reliable delivery through the transactional outbox pattern
- Kafka consumer with manual offset commits and duplicate classification protection
- Multilingual semantic search with `intfloat/multilingual-e5-base` embeddings
- Knowledge-grounded RAG responses
- PostgreSQL and pgvector-backed vector storage
- Alembic database migrations
- Automated API and embedding/search tests

## Architecture

```mermaid
flowchart LR
    Client -->|POST /api/v1/tickets| API[FastAPI]
    API -->|Ticket + OutboxEvent| Postgres[(PostgreSQL + pgvector)]
    Publisher[Outbox Publisher] -->|Poll pending events| Postgres
    Publisher -->|TicketCreated| Kafka[(Apache Kafka)]
    Kafka --> Consumer[Kafka Consumer]
    Consumer -->|Classify ticket| Rules[Rules / Groq]
    Consumer --> Postgres
    Knowledge[Knowledge documents] --> Processor[Document Processor]
    Processor -->|768-dimension chunks| Postgres
```

A ticket and its `TicketCreated` outbox event are committed in the same PostgreSQL transaction. The publisher delivers pending events to Kafka, and the consumer stores one classification per ticket.

## Technology Stack

- Python 3
- FastAPI and Uvicorn
- SQLAlchemy and Alembic
- PostgreSQL 16 with pgvector
- Apache Kafka
- Groq API through the OpenAI-compatible client
- Sentence Transformers (`multilingual-e5-base`)
- Pydantic and pytest

## API Endpoints

| Method | Endpoint                                     | Description                                         |
| ------ | -------------------------------------------- | --------------------------------------------------- |
| `GET`  | `/health`                                    | Service health check                                |
| `POST` | `/api/v1/tickets`                            | Create a ticket and enqueue a `TicketCreated` event |
| `GET`  | `/api/v1/tickets/{ticket_id}`                | Retrieve a ticket                                   |
| `GET`  | `/api/v1/tickets/{ticket_id}/classification` | Retrieve the ticket classification                  |

Interactive API documentation is available at:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Create a ticket

```bash
curl -X POST http://localhost:8000/api/v1/tickets \
  -H "Content-Type: application/json" \
  -d '{
    "subject": "Cannot log in",
    "description": "I cannot access my account after a password reset.",
    "remarks": "Customer is on mobile"
  }'
```

## Prerequisites

- Docker Desktop or another Docker Compose-compatible runtime
- Python 3.10 or newer
- A Groq API key only if LLM classification or RAG generation is used

## Installation

### 1. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

There is currently no dependency lock or requirements file in the repository. Install the project dependencies explicitly:

```bash
pip install fastapi uvicorn sqlalchemy psycopg[binary] pgvector kafka-python \
  openai python-dotenv sentence-transformers pydantic alembic pytest httpx
```

### 3. Start PostgreSQL and Kafka

```bash
docker compose up -d
```

The Compose services expose:

- PostgreSQL: `localhost:5433`
- Kafka: `localhost:9092`

### 4. Configure environment variables

Create a `.env` file in the project root:

```dotenv
DATABASE_URL=postgresql+psycopg://sentinel:sentinel_dev_password@localhost:5433/sentinel
KAFKA_BOOTSTRAP_SERVERS=localhost:9092
CLASSIFIER_PROVIDER=rules
GROQ_API_KEY=
GROQ_MODEL=openai/gpt-oss-20b
```

Set `CLASSIFIER_PROVIDER=groq` and provide `GROQ_API_KEY` to enable LLM classification. If the Groq request fails, classification automatically falls back to rules.

### 5. Apply database migrations

```bash
alembic upgrade head
```

### 6. Ingest the knowledge base

The sample knowledge base is `knowledge_base/refund_policy.txt`:

```bash
python document_processor.py
```

This generates 768-dimension embeddings and stores the resulting chunks in PostgreSQL.

## Running the Application

Start each component in a separate terminal.

### FastAPI server

```bash
uvicorn main:app --reload
```

### Outbox publisher

```bash
python outbox_publisher.py
```

The publisher polls pending outbox records every five seconds and publishes them to the `ticket-events` Kafka topic.

### Kafka consumer

```bash
python kafka_consumer.py
```

The consumer processes `TicketCreated` events and stores classifications in PostgreSQL.

## Ticket Classification

Supported categories:

- Payments
- Refunds
- Account Access
- Technical Support
- General

Supported priorities:

- Low
- Medium
- High
- Critical

The rule-based provider works without an API key. The Groq provider uses structured output and records the selected provider as `groq`; rule fallback is recorded as `rules_fallback`.

## Knowledge Retrieval

The retrieval service accepts multilingual text queries, generates a query embedding, and retrieves the closest knowledge chunks using cosine distance.

Semantic search can be checked with:

```bash
python test_semantic_search.py
python test_multilingual_search.py
```

The RAG service combines retrieved chunks with a Groq-generated answer and includes source metadata. The RAG helpers are implemented for programmatic use and are not currently exposed as FastAPI routes.

## Testing

Run the test suite:

```bash
pytest
```

Run API tests only:

```bash
pytest tests/test_main.py
```

Other test scripts in the repository cover Kafka production, embeddings, LLM classification, semantic search, and multilingual search.

## Project Structure

```text
.
├── main.py                  # FastAPI application and REST routes
├── database.py              # SQLAlchemy engine and database session
├── models.py                # Database models
├── schemas.py               # Pydantic request/response models
├── classifier.py            # Rule-based ticket classifier
├── classifier_service.py    # Provider selection and fallback handling
├── llm_classifier.py        # Groq structured-output classifier
├── kafka_consumer.py        # Ticket event consumer
├── kafka_producer.py        # Kafka event publisher
├── outbox_publisher.py      # Transactional outbox worker
├── document_processor.py    # Knowledge document chunking and ingestion
├── embedding_service.py     # Multilingual embedding generation
├── retrieval_service.py     # Vector similarity search
├── rag_service.py           # Knowledge-grounded answer generation
├── migrations/              # Alembic migration history
├── knowledge_base/          # Source knowledge documents
├── compose.yaml             # PostgreSQL/pgvector and Kafka containers
└── tests/                   # FastAPI test suite
```

## Troubleshooting

- If PostgreSQL is unavailable, verify Docker containers with `docker compose ps`.
- If Kafka connections fail, confirm that Kafka is running and reachable at `localhost:9092`.
- If the Groq provider fails, verify `GROQ_API_KEY`, `GROQ_MODEL`, and network access.
- If embedding ingestion fails, confirm that `sentence-transformers` is installed and the database migrated to the 768-dimension vector schema.
- Stop local infrastructure with `docker compose down`. Add `-v` only when you also want to delete PostgreSQL data.
