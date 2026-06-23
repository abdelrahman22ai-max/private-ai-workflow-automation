"""
email_classifier.py
-------------------
Classifies emails by category and priority using keyword-based rules.
Supports both English and Arabic keywords.
Ready for future Ollama/local LLM integration.
"""

# ─────────────────────────────────────────────
# Keyword dictionaries
# ─────────────────────────────────────────────

KEYWORDS = {
    "Sales": [
        "price", "quote", "interested", "service", "pricing", "package",
        "offer", "proposal", "buy", "purchase", "cost", "enterprise",
        # Arabic
        "سعر", "خدمة", "عرض", "مهتم"
    ],
    "Support": [
        "help", "issue", "problem", "support", "error", "bug",
        "cannot", "broken", "fix", "login", "access", "account",
        # Arabic
        "مشكلة", "مساعدة", "دعم"
    ],
    "Complaint": [
        "angry", "complaint", "bad service", "not satisfied", "terrible",
        "unacceptable", "rude", "unhelpful", "disappointing", "formal complaint",
        # Arabic
        "شكوى", "سيء", "غير راضي"
    ],
    "Invoice": [
        "invoice", "payment", "bill", "receipt", "due", "amount due",
        "bank transfer", "payable", "billing",
        # Arabic
        "فاتورة", "دفع", "إيصال"
    ],
    "Spam": [
        "winner", "free money", "prize", "congratulations", "lucky",
        "claim", "limited time", "reward", "promotion", "selected"
    ],
    "Urgent": [
        "urgent", "asap", "immediately", "right now", "emergency",
        "critical", "outage", "down", "escalate",
        # Arabic
        "عاجل", "بسرعة", "فورًا"
    ],
}

PRIORITY_KEYWORDS = {
    "High": [
        "urgent", "asap", "immediately", "critical", "outage", "emergency",
        "right now", "escalate", "عاجل", "فورًا", "بسرعة",
        "complaint", "not satisfied", "angry", "terrible"
    ],
    "Medium": [
        "invoice", "payment", "issue", "problem", "help", "support",
        "interested", "quote", "pricing", "مشكلة", "مساعدة", "فاتورة"
    ],
}


def classify_email(subject: str, body: str) -> dict:
    """
    Classifies an email into a category and assigns a priority level.

    Args:
        subject: Email subject line
        body: Email body text

    Returns:
        dict with 'category' and 'priority' keys
    """
    combined = (subject + " " + body).lower()

    # ── Determine category ────────────────────
    detected_category = "General"
    # Order matters: Spam and Urgent checked early to avoid misclassification
    check_order = ["Spam", "Urgent", "Complaint", "Invoice", "Support", "Sales"]

    for category in check_order:
        keywords = KEYWORDS.get(category, [])
        for kw in keywords:
            if kw.lower() in combined:
                detected_category = category
                break
        if detected_category != "General":
            break

    # ── Determine priority ────────────────────
    detected_priority = "Low"
    for priority in ["High", "Medium"]:
        kws = PRIORITY_KEYWORDS.get(priority, [])
        for kw in kws:
            if kw.lower() in combined:
                detected_priority = priority
                break
        if detected_priority != "Low":
            break

    # Spam is always Low priority
    if detected_category == "Spam":
        detected_priority = "Low"

    return {
        "category": detected_category,
        "priority": detected_priority,
    }
