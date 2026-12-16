
import os

from dotenv import load_dotenv

from classifier import classify_ticket as classify_with_rules


load_dotenv()


def classify_ticket(subject: str, description: str) -> dict:
    provider = os.getenv("CLASSIFIER_PROVIDER", "rules").lower()
    print(f"[Classifier] Selected provider: {provider}", flush=True)
    if provider == "rules":
        print("[Classifier] Using rule-based classifier.", flush=True)
        return classify_with_rules(subject, description)

    if provider == "groq":
        try:
            print("[Classifier] Sending ticket to Groq...", flush=True)
            from llm_classifier import classify_ticket_with_llm

            return classify_ticket_with_llm(subject, description)

        except Exception as exc:
            print(f"LLM classification failed: {exc}")
            print("Falling back to rule-based classification.")

            result = classify_with_rules(subject, description)
            result["classification_method"] = "rules_fallback"

            return result

    raise ValueError(f"Unsupported classifier provider: {provider}")
