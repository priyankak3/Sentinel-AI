
from llm_classifier import classify_ticket_with_llm


result = classify_ticket_with_llm(
    subject="I was charged twice",
    description=(
        "My account was charged two times for the same order. "
        "Please help me get the extra payment refunded."
    ),
)

print("LLM classification result:")
print(result)
