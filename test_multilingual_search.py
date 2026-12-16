
from database import SessionLocal
from retrieval_service import search_knowledge


TEST_QUERIES = [
    {
        "language": "English",
        "query": "I was charged twice for my subscription.",
    },
    {
        "language": "Hindi",
        "query": "मेरा पैसा दो बार कट गया। मुझे रिफंड चाहिए।",
    },
    {
        "language": "Marathi",
        "query": "माझे पैसे दोन वेळा कापले गेले. मला रिफंड हवा आहे.",
    },
]


def test_multilingual_search():

    with SessionLocal() as db:

        for test_case in TEST_QUERIES:

            print("\n" + "=" * 60)
            print("Language:", test_case["language"])
            print("Query:", test_case["query"])

            results = search_knowledge(
                query=test_case["query"],
                db=db,
                top_k=3,
            )

            if not results:
                print("No knowledge chunks found.")
                continue

            for rank, result in enumerate(results, start=1):

                print(f"\nResult #{rank}")
                print("Source:", result["source"])
                print("Chunk:", result["chunk_index"])
                print(
                    "Cosine distance:",
                    round(result["cosine_distance"], 4),
                )
                print(
                    "Similarity score:",
                    round(result["similarity_score"], 4),
                )
                print("Content:", result["content"])


if __name__ == "__main__":
    test_multilingual_search()
