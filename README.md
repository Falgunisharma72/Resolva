# Resolva — AI Dispute & Deductions Management Assistant

Resolva is an AI-powered Dispute & Deductions Management Assistant built for EY Finance Operations. It helps deductions analysts and managers triage customer deductions, predict validity with a multi-factor evidence scoring engine, send denial correspondence for invalid claims, approve credit memos for valid trade deductions, and clear low-value items through a tiered write-off workflow.

---

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration — What You Need to Change](#configuration--what-you-need-to-change)
- [Running the App](#running-the-app)
- [Project Structure](#project-structure)
- [Demo Credentials](#demo-credentials)
- [Documentation](#documentation)

---

## Features

| Feature | Description |
|---------|-------------|
| **Role-Based Login** | Deductions Analyst (own portfolio) vs Manager (all portfolios + team analytics + write-off approval queue) |
| **Dashboard** | Aging distribution, deduction type mix donut, validity prediction breakdown, top customers, 6-week recovery forecast, team performance (manager) |
| **AI Chat (Resolva Assistant)** | Gemini-backed chat. Tool-augmented — calls DataService methods for priority lists, aging, win rate, recovery forecast. Markdown responses with next-step buttons |
| **Grouped-by-Customer Worklist** | Deductions grouped by customer, sub-sorted by priority. Customer-level risk badge, open amount, count. Expand to see individual deductions |
| **Urgency Bands** | Critical (>90d, red), High (61-90d, orange), Medium (31-60d, yellow), Low (0-30d, green). Visible as color-coded left borders |
| **Validity Prediction Engine** | Multi-factor scoring (delivery, price vs PO, promo existence, discount window, claim history, documentation). Returns score, predicted_valid, per-factor evidence |
| **Denial Correspondence** | EY-branded HTML denial letters via Gmail SMTP. Subject format: "Deduction Dispute — DED-XXXX — Supporting Documentation Enclosed". Auto-lists attached POD / Invoice / BOL |
| **Credit Memo Approval** | Tiered: analyst up to Rs.50,000, manager up to Rs.500,000. Used to formally approve valid deductions |
| **Write-Off Workflow** | Auto <Rs.5,000, analyst-approved up to Rs.50,000, manager-approved up to Rs.500,000. Queued in writeoff_requests.json |
| **Priority Scoring** | Base urgency + uplifts: high-value (+20), repeat offender (+25), deadline proximity (+30), predicted invalid (+15) |
| **Recovery Forecast** | 6-week projection of expected recoveries from denied deductions, based on historical win rate by type |
| **Action Log** | Full audit trail: denials sent, approvals, write-off requests, notes. Color-coded cards |
| **Proactive Alerts** | Critical-aged items, nearing 60-day dispute deadline, repeat-offender customers, high-value concentrations |
| **Dark / Light Theme** | Dark (default): deep purple (#1a0a2e / #2d1b4e). Light: soft purple (#f3eeff / #ffffff). Accent: EY Yellow (#FFE600) |

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Frontend | Streamlit >= 1.32.0 | Multi-page web app, session state, chat UI, grouped worklist |
| Charts | Plotly >= 5.18.0 | Aging bar, type mix donut, validity breakdown, recovery forecast line |
| Data | Pandas >= 2.1.0 | DataFrame ops: groupby customer, aging buckets, priority scoring, win-rate |
| AI Chat | Google Gemini (2.0 Flash Lite -> Flash fallback) | Tool-augmented chat, function-calling schema mapped to DataService |
| HTTP | requests >= 2.31.0 | Gemini API + Cloud Run email endpoint |
| Config | python-dotenv >= 1.0.0 | Load GEMINI_API_KEY and secrets from .env |
| Email | Gmail SMTP SSL (port 465) | Real denial-correspondence delivery with EY-branded HTML |
| Email (prod) | Cloud Run endpoint | Backup / async delivery channel |
| Persistence | JSON files | action_log.json, writeoff_requests.json |
| Fonts | Google Fonts (DM Sans) | Primary UI font via CSS import |

---

## Prerequisites

- Python 3.10+
- A Gmail account with an App Password (for sending denial emails)
- A Google Gemini API key (free tier works)

---

## Installation

```bash
# Clone the repository
git clone https://github.com/Falgunisharma72/Resolva.git
cd Resolva

# Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or: venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

---

## Configuration — What You Need to Change

### 1. Gmail Credentials (Required for denial email feature)

File: `actions/email_sender.py`

```python
GMAIL_USER = "your-email@gmail.com"          # Your Gmail address
GMAIL_APP_PASSWORD = "xxxx xxxx xxxx xxxx"   # Gmail App Password (not your regular password)
```

**How to get a Gmail App Password:**
1. Go to https://myaccount.google.com/security
2. Enable 2-Step Verification
3. Go to App Passwords
4. Generate a new app password for "Mail"
5. Copy the 16-character password

### 2. Gemini API Key (Required for Resolva chat)

Create a `.env` file at the project root:

```
GEMINI_API_KEY=your_gemini_api_key_here
```

Get a key from https://aistudio.google.com/app/apikey (free tier available).

### 3. Users and Personas

File: `config.py`

```python
USERS = {
    "falguni.sharma": {"password": "analyst123", "role": ANALYST, "name": "Falguni Sharma (FS)", "analyst_id": "D101"},
    "arjun.singh":    {"password": "analyst123", "role": ANALYST, "name": "Arjun Singh (AS)",    "analyst_id": "D102"},
    "deepa.menon":    {"password": "manager123", "role": MANAGER, "name": "Deepa Menon",         "analyst_id": None},
    "vikram.singh":   {"password": "manager123", "role": MANAGER, "name": "Vikram Singh",        "analyst_id": None},
}
```

Add, remove, or modify users as needed.

### 4. Write-Off & Approval Thresholds

File: `config.py`

```python
WRITEOFF_AUTO_THRESHOLD = 5000        # Auto write-off below this
WRITEOFF_ANALYST_THRESHOLD = 50000    # Analyst can approve up to this
WRITEOFF_MANAGER_THRESHOLD = 500000   # Manager approval needed above this

AGING_CRITICAL = 90  # days
AGING_HIGH = 60
AGING_MEDIUM = 30

DEFAULT_DISPUTE_DEADLINE = 60  # days from creation to raise formal dispute
```

### 5. Priority Uplifts

File: `config.py`

```python
HIGH_VALUE_UPLIFT = 20
REPEAT_OFFENDER_UPLIFT = 25
DEADLINE_PROXIMITY_UPLIFT = 30
INVALID_PREDICTION_UPLIFT = 15
```

Adjust to tune how priority scores are calculated.

### 6. Customer Email for Testing

File: `data/mock_data.py`

All 25 mock customers have a shared test email. To receive denial emails yourself, update the `email` field of the customers you want to test with.

### 7. Mock Data Customization

File: `data/mock_data.py`

You can customize:
- **Customers**: 25 Indian companies across 10 industries (Retail, FMCG, Manufacturing, Pharma, Construction, Logistics, Energy, Financial Services, Hospitality, Education, Textiles, IT Services)
- **Deduction types**: 11 types — 4 Trade (promotion, rebate, co-op advertising, slotting fee) + 7 Non-Trade (shortage, damage, pricing, freight, compliance fine, unearned discount, returns)
- **Validity weights**: per-factor weights inside `_compute_validity`
- **Average validity per type**: in `DEDUCTION_TYPES` dict

Random seed is 2026 for reproducibility.

---

## Running the App

```bash
# Start the app
streamlit run app.py

# Or specify a port
streamlit run app.py --server.port 8501

# For headless mode (no browser auto-open)
streamlit run app.py --server.port 8501 --server.headless true
```

The app will be available at `http://localhost:8501` (or your specified port).

---

## Project Structure

```
Resolva/
|-- app.py                      # Main entry point, login, home page, theme toggle
|-- config.py                   # EY colors, aging thresholds, priority uplifts, write-off tiers, users
|-- shared_sidebar.py           # Sidebar navigation, role display, sign out
|-- persistence.py              # JSON read/write: action_log, writeoff_requests
|-- requirements.txt            # Python dependencies
|
|-- pages/
|   |-- 1_Dashboard.py          # KPIs, aging bar, type mix, validity breakdown, recovery forecast
|   |-- 2_Assistant.py          # Resolva chat UI (Gemini-backed), suggested questions
|   |-- 3_Deductions.py         # Grouped-by-customer worklist, urgency bands, per-deduction actions
|   |-- 4_Actions.py            # Action log audit trail, color-coded cards
|
|-- assistant/
|   |-- chat_engine.py          # Gemini REST calls, tool selection, response formatting
|   |-- prompts.py              # Analyst + Manager system prompts (with guardrails)
|   |-- tools.py                # Function-calling schema mapped to DataService methods
|
|-- charts/
|   |-- aging_charts.py         # Aging distribution bar (0-30, 31-60, 61-90, >90)
|   |-- deduction_charts.py     # Type mix donut, validity breakdown, top customers bar
|   |-- kpi_charts.py           # Recovery forecast line, win-rate by type, team performance
|
|-- data/
|   |-- mock_data.py            # 25 companies, 11 deduction types, ~150 deductions, _compute_validity
|   |-- data_service.py         # DeductionsDataService class
|   |-- action_log.json         # Persisted action log
|   |-- writeoff_requests.json  # Write-off request queue
|
|-- actions/
|   |-- email_sender.py         # Gmail SMTP: send_denial_email (EY-branded HTML)
|
|-- assets/                     # Static assets (logos, images)
|-- EY-LOGO-800X800-768x768.gif # EY logo
```

---

## Demo Credentials

| Role | Username | Password |
|------|----------|----------|
| Deductions Analyst | `falguni.sharma` | `analyst123` |
| Deductions Analyst | `arjun.singh` | `analyst123` |
| Deductions Manager | `deepa.menon` | `manager123` |
| Deductions Manager | `vikram.singh` | `manager123` |

---

## Documentation

The `/EY_project/docs/` folder contains the full SRS/SDS document:

- **Resolva_SRS_SDS_Document.docx** — System architecture (4-layer diagram, data flow for validity prediction and resolution, user workflow flowchart), complete tech stack table, and feature-by-feature coverage with implementation details for all 12 features including the validity prediction engine, write-off workflow, credit memo approval tiers, denial correspondence, and recovery forecast.

---

## Notes

- The app works fully with mock data out of the box — no external services needed for a demo, except Gemini for the chat feature
- Denial email sending requires valid Gmail credentials with an App Password
- Chat requires a Gemini API key (free tier works)
- All action logs and write-off requests are stored as JSON files in the `data/` directory
- The app is designed for the Indian market: INR currency, Indian company names, Indian retailer portals (FreshBasket, MegaMart, MedLife, etc.)
- Random seed (2026) ensures consistent mock data across restarts
- 4 functional pages covering the complete deductions resolution lifecycle
