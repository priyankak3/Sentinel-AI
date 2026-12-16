def classify_ticket(subject: str, description: str) -> dict:
    text = f"{subject} {description}".lower()

    # Category classification
    if any(word in text for word in [
        "payment",
        "charged",
        "transaction",
        "billing",
        "invoice",
    ]):
        category = "Payments"

    elif any(word in text for word in [
        "refund",
        "reimbursement",
        "money back",
    ]):
        category = "Refunds"

    elif any(word in text for word in [
        "login",
        "log in",
        "password",
        "account locked",
        "sign in",
    ]):
        category = "Account Access"

    elif any(word in text for word in [
        "bug",
        "error",
        "crash",
        "not working",
        "technical",
    ]):
        category = "Technical Support"

    else:
        category = "General"

    # Priority classification
    if any(word in text for word in [
        "fraud",
        "hacked",
        "data breach",
        "security breach",
        "data loss",
    ]):
        priority = "Critical"
        reason = "Potential security incident or data loss."

    elif any(word in text for word in [
        "cannot access",
        "can't access",
        "account locked",
        "payment failed",
        "charged twice",
        "service down",
    ]):
        priority = "High"
        reason = "The ticket describes a significant service or account issue."

    elif any(word in text for word in [
        "refund delayed",
        "not received",
        "not working",
        "error",
    ]):
        priority = "Medium"
        reason = "The ticket describes an issue requiring support attention."

    else:
        priority = "Low"
        reason = "No urgent issue was detected."

    return {
        "category": category,
        "priority": priority,
        "reason": reason,
        "classification_method": "rules",
    }