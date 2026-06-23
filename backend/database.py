"""
database.py
-----------
SQLite database setup and helper functions.
Auto-creates tables on first run — no migrations needed.
"""

import sqlite3
from pathlib import Path
from datetime import datetime

# Database lives in the project root
DB_PATH = Path(__file__).parent.parent / "private_ai.db"


def get_connection() -> sqlite3.Connection:
    """Returns a SQLite connection with row_factory for dict-like access."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """
    Creates all tables if they do not already exist.
    Safe to call multiple times (idempotent).
    """
    conn = get_connection()
    cur = conn.cursor()

    # ── emails table ──────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS emails (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            sender      TEXT    NOT NULL,
            subject     TEXT    NOT NULL,
            body        TEXT    NOT NULL,
            category    TEXT    NOT NULL DEFAULT 'General',
            priority    TEXT    NOT NULL DEFAULT 'Low',
            status      TEXT    NOT NULL DEFAULT 'Pending',
            draft_reply TEXT,
            created_at  TEXT    NOT NULL
        )
    """)

    # ── invoices table ────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            vendor         TEXT,
            invoice_number TEXT,
            date           TEXT,
            subtotal       TEXT,
            total          TEXT,
            tax            TEXT,
            status         TEXT,
            created_at     TEXT    NOT NULL
        )
    """)

    # ── activity_logs table ───────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS activity_logs (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            message    TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# ─────────────────────────────────────────────
# Email helpers
# ─────────────────────────────────────────────

def insert_email(sender, subject, body, category, priority, draft_reply) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO emails (sender, subject, body, category, priority, status, draft_reply, created_at)
        VALUES (?, ?, ?, ?, ?, 'Pending', ?, ?)
    """, (sender, subject, body, category, priority, draft_reply, datetime.utcnow().isoformat()))
    conn.commit()
    row_id = cur.lastrowid
    conn.close()
    return row_id


def get_all_emails() -> list:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM emails ORDER BY created_at DESC")
    rows = [dict(row) for row in cur.fetchall()]
    conn.close()
    return rows


def get_email_by_id(email_id: int) -> dict | None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM emails WHERE id = ?", (email_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def update_email_reply(email_id: int, draft_reply: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE emails SET draft_reply = ? WHERE id = ?", (draft_reply, email_id))
    conn.commit()
    conn.close()


def approve_email(email_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE emails SET status = 'Approved' WHERE id = ?", (email_id,))
    conn.commit()
    conn.close()


# ─────────────────────────────────────────────
# Invoice helpers
# ─────────────────────────────────────────────

def insert_invoice(vendor, invoice_number, date, subtotal, total, tax, status) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO invoices (vendor, invoice_number, date, subtotal, total, tax, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (vendor, invoice_number, date, subtotal, total, tax, status, datetime.utcnow().isoformat()))
    conn.commit()
    row_id = cur.lastrowid
    conn.close()
    return row_id


def get_latest_invoice() -> dict | None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM invoices ORDER BY created_at DESC LIMIT 1")
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def get_all_invoices() -> list:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM invoices ORDER BY created_at DESC")
    rows = [dict(row) for row in cur.fetchall()]
    conn.close()
    return rows


# ─────────────────────────────────────────────
# Activity log helpers
# ─────────────────────────────────────────────

def log_activity(message: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO activity_logs (message, created_at) VALUES (?, ?)",
        (message, datetime.utcnow().isoformat())
    )
    conn.commit()
    conn.close()


def get_recent_activity(limit: int = 10) -> list:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM activity_logs ORDER BY created_at DESC LIMIT ?", (limit,))
    rows = [dict(row) for row in cur.fetchall()]
    conn.close()
    return rows
