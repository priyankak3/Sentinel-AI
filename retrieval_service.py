
from embedding_service import generate_embedding
from models import KnowledgeChunk


def search_knowledge(
    query: str,
    db,
    top_k: int = 3,
) -> list[dict]:
    """
    Retrieve the most relevant knowledge chunks.

    Supports multilingual queries against the indexed
    knowledge base using multilingual embeddings.
    """

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    # 1. Convert the customer query into a multilingual embedding.
    query_embedding = generate_embedding(
        query,
        input_type="query",
    )

    # 2. Calculate cosine distance inside PostgreSQL.
    distance = KnowledgeChunk.embedding.cosine_distance(
        query_embedding
    ).label("distance")

    # 3. Retrieve the closest matching knowledge chunks.
    results = (
        db.query(KnowledgeChunk, distance)
        .order_by(distance)
        .limit(top_k)
        .all()
    )

    # 4. Format the retrieved results.
    retrieved_chunks = []

    for chunk, cosine_distance in results:
        cosine_distance = float(cosine_distance)

        retrieved_chunks.append({
            "id": chunk.id,
            "source": chunk.source,
            "chunk_index": chunk.chunk_index,
            "content": chunk.content,
            "cosine_distance": cosine_distance,
            "similarity_score": 1.0 - cosine_distance,
        })

    return retrieved_chunks
