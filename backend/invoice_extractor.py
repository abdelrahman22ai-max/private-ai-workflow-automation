"""
invoice_extractor.py
--------------------
Extracts structured invoice fields from a plain-text invoice file.
Uses regex and simple text parsing — ready for PDF/Ollama upgrade.
"""

import re
from pathlib import Path


# Path to the sample invoice (relative to project root)
INVOICE_FILE = Path(__file__).parent.parent / "data" / "sample_invoice.txt"


def extract_invoice(file_path: Path = None) -> dict:
    """
    Reads an invoice text file and extracts key fields using regex.

    Args:
        file_path: Optional path override. Defaults to data/sample_invoice.txt.

    Returns:
        dict with invoice fields or error message.
    """
    target = file_path or INVOICE_FILE

    if not target.exists():
        return {"error": f"Invoice file not found: {target}"}

    text = target.read_text(encoding="utf-8")

    def find(pattern: str, default: str = "N/A") -> str:
        match = re.search(pattern, text, re.IGNORECASE)
        return match.group(1).strip() if match else default

    vendor         = find(r"Vendor:\s*(.+)")
    invoice_number = find(r"Invoice Number:\s*(.+)")
    date           = find(r"Date:\s*(\d{1,2}\s+\w+\s+\d{4})")
    subtotal       = find(r"Subtotal:\s*([£\$€][\d,\.]+)")
    tax            = find(r"Tax[^:]*:\s*([£\$€][\d,\.]+)")
    # Negative lookbehind ensures we skip 'Subtotal:' lines
    total          = find(r"(?<!Sub)Total[^:]*:\s*([£\$€][\d,\.]+)")
    status         = find(r"Status:\s*(.+)")

    return {
        "vendor":          vendor,
        "invoice_number":  invoice_number,
        "date":            date,
        "subtotal":        subtotal,
        "tax":             tax,
        "total":           total,
        "status":          status,
    }
