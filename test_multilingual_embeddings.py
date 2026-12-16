
from embedding_service import generate_embedding

test_queries = [
    "I was charged twice for my subscription.",
    "मेरा पैसा दो बार कट गया।",
    "माझे पैसे दोन वेळा कापले गेले.",
]

for query in test_queries:
    embedding = generate_embedding(
        query,
        input_type="query",
    )

    print("\nText:", query)
    print("Embedding dimensions:", len(embedding))
    print("First 5 values:", embedding[:5])
