"""
automation.py
-------------
Orchestrates the full automation pipeline:
  1. Load sample emails
  2. Classify each email
  3. Generate a draft reply
  4. Save to SQLite
"""

import json
from pathlib import Path

from backend.email_classifier import classify_email
from backend.reply_generator import generate_reply
from backend import database as db

EMAILS_FILE = Path(__file__).parent.parent / "data" / "sample_emails.json"


def run_email_pipeline() -> list:
    """
    Reads sample_emails.json, classifies and replies to each, saves to DB.
    Returns a list of processed email dicts.
    """
    if not EMAILS_FILE.exists():
        raise FileNotFoundError(f"Email file not found: {EMAILS_FILE}")

    raw_emails = json.loads(EMAILS_FILE.read_text(encoding="utf-8"))
    results = []

    for email in raw_emails:
        sender  = email.get("sender", "unknown@unknown.com")
        subject = email.get("subject", "")
        body    = email.get("body", "")

        # Classify
        classification = classify_email(subject, body)
        category = classification["category"]
        priority = classification["priority"]

        # Generate draft reply
        draft = generate_reply(category, sender, subject)

        # Save to DB
        email_id = db.insert_email(sender, subject, body, category, priority, draft)

        # Log activity
        db.log_activity(f"Email classified as {category} — from {sender}")

        results.append({
            "id":           email_id,
            "sender":       sender,
            "subject":      subject,
            "body":         body,
            "category":     category,
            "priority":     priority,
            "status":       "Pending",
            "draft_reply":  draft,
        })

    return results
