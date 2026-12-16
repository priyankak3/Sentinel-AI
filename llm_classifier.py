
import os

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel
from typing import Literal


load_dotenv()


class TicketClassificationResult(BaseModel):
    category: Literal[
        "Payments",
        "Refunds",
        "Account Access",
        "Technical Support",
        "General",
    ]

    priority: Literal[
        "Low",
        "Medium",
        "High",
        "Critical",
    ]

    reason: str


def classify_ticket_with_llm(
    subject: str,
    description: str,
) -> dict:

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing from .env")

    client = OpenAI(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1",
    )

    model = os.getenv(
        "GROQ_MODEL",
        "openai/gpt-oss-20b",
    )

    response = client.responses.parse(
        model=model,
        input=[
            {
                "role": "system",
                "content": (
                    "You are a customer support ticket classifier. "
                    "Classify tickets accurately. "
                    "Use Critical for potential fraud, hacking, "
                    "security breaches, or data loss. "
                    "Use High for major account or payment failures. "
                    "Use Medium for issues needing support attention. "
                    "Use Low for ordinary queries. "
                    "Only use the allowed categories and priorities."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Subject: {subject}\n"
                    f"Description: {description}"
                ),
            },
        ],
        text_format=TicketClassificationResult,
    )

    result = response.output_parsed

    if result is None:
        raise ValueError(
            "The LLM did not return a valid classification."
        )

    return {
        "category": result.category,
        "priority": result.priority,
        "reason": result.reason,
        "classification_method": "groq",
    }
