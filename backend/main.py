"""
main.py
-------
FastAPI application entry point.
Run with: uvicorn backend.main:app --reload
Dashboard: http://localhost:8000/static/index.html
"""

import csv
from pathlib import Path
from datetime import datetime

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend import database as db
from backend.automation import run_email_pipeline
from backend.invoice_extractor import extract_invoice
from backend.reply_generator import generate_reply

# ─────────────────────────────────────────────
# App setup
# ─────────────────────────────────────────────

app = FastAPI(
    title="Private AI Workflow Automation",
    description="Local-only AI automation for emails and invoices.",
    version="1.0.0",
)

# Allow all origins (local development only)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve frontend files from /static
STATIC_DIR = Path(__file__).parent.parent / "static"
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Ensure DB tables exist on startup
db.init_db()

# Ensure exports directory exists
EXPORTS_DIR = Path(__file__).parent.parent / "data" / "exports"
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)


# ─────────────────────────────────────────────
# Request / Response models
# ─────────────────────────────────────────────

class EmailIdRequest(BaseModel):
    email_id: int


# ─────────────────────────────────────────────
# Routes
# ─────────────────────────────────────────────

@app.get("/health")
def health():
    """Health check — confirms the server is running locally."""
    return {
        "status": "ok",
        "mode": "local",
        "privacy": "enabled",
        "timestamp": datetime.utcnow().isoformat(),
    }


@app.get("/api/dashboard")
def get_dashboard():
    """Returns high-level dashboard statistics."""
    emails    = db.get_all_emails()
    invoices  = db.get_all_invoices()
    activity  = db.get_recent_activity(limit=10)

    emails_processed  = len(emails)
    draft_replies     = sum(1 for e in emails if e.get("draft_reply") and e["draft_reply"] != "No reply recommended.")
    invoices_extracted = len(invoices)
    # Rough estimate: 5 minutes saved per email, 15 per invoice
    time_saved = round((emails_processed * 5 + invoices_extracted * 15) / 60, 1)

    return {
        "emails_processed":   emails_processed,
        "draft_replies":      draft_replies,
        "invoices_extracted": invoices_extracted,
        "time_saved":         time_saved,
        "recent_activity":    activity,
    }


@app.get("/api/emails")
def get_emails():
    """Returns all classified emails from the database."""
    return {"emails": db.get_all_emails()}


@app.post("/api/process-emails")
def process_emails():
    """
    Loads sample emails, classifies them, generates draft replies,
    and saves everything to SQLite.
    """
    try:
        results = run_email_pipeline()
        db.log_activity(f"Batch processed {len(results)} emails successfully.")
        return {"processed": len(results), "emails": results}
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/regenerate-reply")
def regenerate_reply(req: EmailIdRequest):
    """Generates a fresh draft reply for an existing email."""
    email = db.get_email_by_id(req.email_id)
    if not email:
        raise HTTPException(status_code=404, detail="Email not found.")

    new_draft = generate_reply(
        email["category"],
        email["sender"],
        email["subject"],
    )
    # Append a regeneration note so the user can see it changed
    new_draft += "\n\n[Regenerated at " + datetime.utcnow().strftime("%H:%M UTC") + "]"

    db.update_email_reply(req.email_id, new_draft)
    db.log_activity(f"Draft regenerated for email #{req.email_id} ({email['sender']})")

    return {"email_id": req.email_id, "draft_reply": new_draft}


@app.post("/api/approve-reply")
def approve_reply(req: EmailIdRequest):
    """Marks a draft reply as approved."""
    email = db.get_email_by_id(req.email_id)
    if not email:
        raise HTTPException(status_code=404, detail="Email not found.")

    db.approve_email(req.email_id)
    db.log_activity(f"Draft approved for email #{req.email_id} ({email['sender']})")

    return {"email_id": req.email_id, "status": "Approved"}


@app.post("/api/process-invoice")
def process_invoice():
    """Extracts invoice data from sample_invoice.txt and saves to SQLite."""
    data = extract_invoice()

    if "error" in data:
        raise HTTPException(status_code=404, detail=data["error"])

    invoice_id = db.insert_invoice(
        vendor         = data.get("vendor", ""),
        invoice_number = data.get("invoice_number", ""),
        date           = data.get("date", ""),
        subtotal       = data.get("subtotal", ""),
        total          = data.get("total", ""),
        tax            = data.get("tax", ""),
        status         = data.get("status", "Pending"),
    )
    db.log_activity(f"Invoice {data.get('invoice_number', 'N/A')} processed and extracted locally.")

    return {"invoice_id": invoice_id, "invoice": data}


@app.post("/api/export-invoice-csv")
def export_invoice_csv():
    """Exports the latest invoice data to data/exports/invoice_export.csv."""
    invoice = db.get_latest_invoice()
    if not invoice:
        raise HTTPException(status_code=404, detail="No invoice found. Process an invoice first.")

    csv_path = EXPORTS_DIR / "invoice_export.csv"
    fieldnames = ["id", "vendor", "invoice_number", "date", "subtotal", "total", "tax", "status", "created_at"]

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerow({k: invoice.get(k, "") for k in fieldnames})

    db.log_activity(f"Invoice {invoice.get('invoice_number', 'N/A')} exported to CSV.")

    return {
        "success": True,
        "file": str(csv_path),
        "message": f"Invoice exported to data/exports/invoice_export.csv",
    }
