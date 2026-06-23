# 🔒 Private AI Workflow Automation

> A local-only AI automation dashboard that classifies business emails, generates professional draft replies, and extracts invoice data — all without sending a single byte to the cloud.

---

## 📋 Project Overview

Private AI Workflow Automation is a portfolio-ready MVP that demonstrates how businesses can automate repetitive email and invoice tasks using rule-based AI logic that runs entirely on your local machine. No internet required. No API keys. No subscriptions.

---

## ✨ Features

| Feature | Description |
|---|---|
| 📧 Email Classification | Classifies emails into Sales, Support, Complaint, Invoice, Spam, Urgent, or General |
| 🤖 Draft Reply Generation | Generates professional draft replies based on email category |
| 🧾 Invoice Extraction | Extracts vendor, invoice number, date, tax, and total from text invoices |
| 📊 CSV Export | Exports invoice data to `data/exports/invoice_export.csv` |
| 🌐 Arabic Language Support | Detects Arabic keywords for classification |
| 📈 Live Dashboard | Real-time stats, activity log, and queue management |
| 🔒 Privacy First | All processing happens locally — zero cloud dependency |

---

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.10+ · FastAPI · Uvicorn |
| Database | SQLite (via built-in `sqlite3`) |
| Frontend | Vanilla HTML · CSS · JavaScript |
| AI Logic | Rule-based keyword classifier (Ollama-ready) |
| Data | Local JSON emails · Local TXT invoice |

---

## 🔐 Why Privacy / Offline AI Matters

Traditional SaaS automation tools send your confidential business emails, customer data, and financial invoices to third-party cloud servers for processing. This creates:

- **Legal risk** — GDPR, HIPAA, and corporate data policies may prohibit this
- **Security exposure** — data breaches at cloud providers affect your clients
- **Vendor lock-in** — you depend on uptime, pricing, and policy changes

This project proves that powerful AI automation can run **entirely on your hardware**, giving you full data sovereignty without sacrificing functionality.

---

## 📁 Project Structure

```
private-ai-workflow-automation/
├── backend/
│   ├── __init__.py          # Python package marker
│   ├── main.py              # FastAPI app + all API routes
│   ├── email_classifier.py  # Keyword-based email classifier (EN + AR)
│   ├── reply_generator.py   # Professional draft reply templates
│   ├── invoice_extractor.py # Regex-based invoice text parser
│   ├── database.py          # SQLite setup + CRUD helpers
│   └── automation.py        # Pipeline: load → classify → reply → save
├── data/
│   ├── sample_emails.json   # 8 sample emails (EN + AR)
│   ├── sample_invoice.txt   # Sample invoice for extraction
│   └── exports/
│       └── invoice_export.csv  (generated on export)
├── static/
│   ├── index.html           # Dashboard UI
│   ├── style.css            # Premium design system
│   └── app.js               # Frontend logic + API calls
├── private_ai.db            # SQLite database (auto-created)
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## ⚙️ Installation

### 1. Clone or download the project

```bash
cd private-ai-workflow-automation
```

### 2. Create a virtual environment (recommended)

```bash
python3 -m venv .venv
source .venv/bin/activate      # macOS / Linux
# .venv\Scripts\activate       # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🚀 How to Run Locally

From the project root directory:

```bash
uvicorn backend.main:app --reload
```

The server starts at: **http://localhost:8000**

If port 8000 is busy:

```bash
uvicorn backend.main:app --reload --port 8001
```

---

## 🖥 How to Open the Dashboard

Once the server is running, open your browser and go to:

```
http://localhost:8000/static/index.html
```

---

## 🧪 Testing Guide

### 1. Health Check

Open in browser or run:

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{"status": "ok", "mode": "local", "privacy": "enabled"}
```

---

### 2. Test Email Classification

**Option A — Dashboard UI:**
1. Open `http://localhost:8000/static/index.html`
2. Click **"Process New Files"** (orange button, top right)
3. Watch the Email Classification Queue populate with 8 emails

**Option B — API:**
```bash
curl -X POST http://localhost:8000/api/process-emails
```

---

### 3. Test Draft Reply

1. Click any row in the Email Classification Queue
2. The "Latest AI Draft" panel will show the generated reply
3. Click **Edit** to modify the draft inline
4. Click **Regenerate** (↺) to get a fresh version
5. Click **Approve** to mark as approved — the status badge updates

---

### 4. Test Invoice Extraction

1. Click **"Process Invoice"** in the Invoice Ready card
2. Data is extracted from `data/sample_invoice.txt`
3. Fields shown: Vendor, Invoice #, Date, Subtotal, Tax, Total

**API:**
```bash
curl -X POST http://localhost:8000/api/process-invoice
```

---

### 5. Export to CSV

1. After processing an invoice, click **"Export to CSV"**
2. File is created at: `data/exports/invoice_export.csv`

**API:**
```bash
curl -X POST http://localhost:8000/api/export-invoice-csv
```

---

### 6. Offline Verification

To confirm the project requires no internet:
1. Disconnect from the internet (turn off Wi-Fi)
2. Start the server: `uvicorn backend.main:app --reload`
3. Open `http://localhost:8000/static/index.html`
4. Process emails and invoices — everything works offline ✓

---

## 🔮 Future Improvements

| Feature | Description |
|---|---|
| 🦙 Ollama/Qwen LLM | Replace rule-based logic with local LLM via Ollama API |
| 📬 Gmail Integration | Connect to real Gmail inbox via OAuth2 |
| 📊 Google Sheets Export | Push processed data directly to Google Sheets |
| 📄 PDF Invoice Parsing | Use `pdfplumber` or `pypdf2` for real PDF extraction |
| 🔐 User Authentication | Add basic login with JWT tokens |
| 🐳 Docker Deployment | Package the full app as a Docker container |
| 🌍 Multi-language Support | Extend Arabic classifier to full NLP |
| 📱 Mobile Responsive | Full mobile-first layout improvements |

---

## 📜 License

This project is open-source and free to use for personal and commercial portfolio projects.

---

*Built with ❤️ — 100% local, 100% private.*
