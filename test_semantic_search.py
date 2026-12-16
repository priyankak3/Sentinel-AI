
from database import SessionLocal
from retrieval_service import search_knowledge


def test_search():
    query = "My money was deducted two times for one order."

    with SessionLocal() as db:
        results = search_knowledge(
            query=query,
            db=db,
            top_k=3,
        )

        print("\nCustomer query:")
        print(query)

        print("\nRetrieved knowledge:")

        for result in results:
            print("\n------------------------------")
            print("Source:", result["source"])
            print("Chunk:", result["chunk_index"])
            print("Cosine distance:", result["cosine_distance"])
            print("Similarity score:", result["similarity_score"])
            print("Content:", result["content"])


if __name__ == "__main__":
    test_search()
