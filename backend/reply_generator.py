"""
reply_generator.py
------------------
Generates professional draft replies based on email category.
Rule-based for v1 — ready for Ollama/local LLM integration.
"""

REPLY_TEMPLATES = {
    "Sales": (
        "Hello,\n\n"
        "Thank you for your interest in our services. We have received your inquiry "
        "and our team will contact you shortly with detailed information, pricing, "
        "and a tailored proposal.\n\n"
        "We look forward to discussing how we can help your business.\n\n"
        "Best regards,\nThe Sales Team"
    ),
    "Support": (
        "Hello,\n\n"
        "Thank you for contacting our support team. We have received your message "
        "and our technical team will review the issue shortly. You can expect a "
        "response within 24 hours.\n\n"
        "If the matter is urgent, please do not hesitate to follow up.\n\n"
        "Best regards,\nSupport Team"
    ),
    "Complaint": (
        "Hello,\n\n"
        "We sincerely apologise for the experience you have had. Your complaint has "
        "been received and has been escalated to our quality assurance team for an "
        "immediate review.\n\n"
        "We take all feedback seriously and are committed to resolving this matter "
        "promptly. A dedicated team member will be in touch with you shortly.\n\n"
        "Best regards,\nCustomer Relations Team"
    ),
    "Invoice": (
        "Hello,\n\n"
        "Thank you for sending the invoice. We confirm that it has been received by "
        "our accounts team and will be processed within the agreed payment terms.\n\n"
        "Should you have any questions regarding the payment, please feel free to "
        "reach out to our billing department.\n\n"
        "Best regards,\nAccounts Team"
    ),
    "Spam": "No reply recommended.",
    "Urgent": (
        "Hello,\n\n"
        "We have received your urgent message and it has been immediately escalated "
        "to our priority response team. We are treating this with the highest level "
        "of urgency.\n\n"
        "A specialist will contact you as soon as possible.\n\n"
        "Best regards,\nPriority Response Team"
    ),
    "General": (
        "Hello,\n\n"
        "Thank you for your message. We have received your enquiry and a member of "
        "our team will review it and get back to you as soon as possible.\n\n"
        "We appreciate your interest and look forward to assisting you.\n\n"
        "Best regards,\nThe Team"
    ),
}


def generate_reply(category: str, sender: str = "", subject: str = "") -> str:
    """
    Returns a professional draft reply for a given email category.

    Args:
        category: Email category (Sales, Support, Complaint, etc.)
        sender: Sender email address (for future personalisation)
        subject: Email subject (for future personalisation)

    Returns:
        Draft reply string
    """
    return REPLY_TEMPLATES.get(category, REPLY_TEMPLATES["General"])
