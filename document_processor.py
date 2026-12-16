
from os import path
from pathlib import Path

from embedding_service import generate_embedding
from database import SessionLocal
from models import KnowledgeChunk


CHUNK_SIZE = 500
CHUNK_OVERLAP = 50


def split_into_chunks(text: str) -> list[str]:
    """
    Split text into overlapping character-based chunks.
    """

    text = text.strip()

    if not text:
        return []

    chunks = []
    start = 0

    while start < len(text):
        end = start + CHUNK_SIZE

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks


def ingest_document(file_path: str):
    """
    Read a document, generate embeddings and save chunks.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Document not found: {file_path}")

    text = path.read_text(encoding="utf-8")

    chunks = split_into_chunks(text)

    if not chunks:
        raise ValueError("Document is empty.")

    with SessionLocal() as db:
        try:
            # Remove existing chunks from this source.
            db.query(KnowledgeChunk).filter(
                KnowledgeChunk.source == path.name
            ).delete(synchronize_session=False)

            for index, chunk in enumerate(chunks):
                embedding = generate_embedding(chunk,input_type="passage",)

                knowledge_chunk = KnowledgeChunk(
                    source=path.name,
                    chunk_index=index,
                    content=chunk,
                    embedding=embedding,
                )

                db.add(knowledge_chunk)

            db.commit()

            print(
                f"Successfully ingested {path.name}: "
                f"{len(chunks)} chunks."
            )

        except Exception:
            db.rollback()
            raise


if __name__ == "__main__":
    ingest_document("knowledge_base/refund_policy.txt")
