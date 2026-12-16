
from sentence_transformers import SentenceTransformer

MODEL_NAME = "intfloat/multilingual-e5-base"

# Load the model once when this module is imported.
embedding_model = SentenceTransformer(MODEL_NAME)


def generate_embedding(
    text: str,
    input_type: str = "query",
) -> list[float]:
    """
    Generate a multilingual embedding.

    input_type:
        query   -> Customer question
        passage -> Knowledge-base document
    """

    if not text or not text.strip():
        raise ValueError("Cannot generate an embedding for empty text.")

    if input_type not in ("query", "passage"):
        raise ValueError("input_type must be 'query' or 'passage'.")

    # E5 models expect different prefixes for queries and documents.
    formatted_text = f"{input_type}: {text.strip()}"

    embedding = embedding_model.encode(
        formatted_text,
        normalize_embeddings=True,
    )

    return embedding.tolist()
