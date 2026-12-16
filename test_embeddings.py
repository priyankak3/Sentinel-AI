
from embedding_service import generate_embedding


text = "I was charged twice for my subscription."

embedding = generate_embedding(text)

print("Original text:", text)
print("Embedding dimensions:", len(embedding))
print("First 10 values:", embedding[:10])
