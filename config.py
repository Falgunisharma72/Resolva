"""Centralized configuration for the Dispute Management Assistant PoC."""

# EY Branding Colors
EY_YELLOW = "#FFE600"
EY_DARK = "#2E2E38"
EY_GRAY = "#7D7D8A"
EY_LIGHT_GRAY = "#C4C4CD"
EY_BG = "#F6F6FA"
EY_WHITE = "#FFFFFF"

# Dark mode colors
DARK_BG = "#1a1a2e"
DARK_CARD = "#16213e"
DARK_TEXT = "#e0e0e0"

# Chart color palette
CHART_COLORS = [EY_YELLOW, EY_DARK, EY_GRAY, "#4B8BBE", "#E74C3C", "#2ECC71", "#9B59B6"]

# Deduction aging thresholds (days)
AGING_CRITICAL = 90
AGING_HIGH = 60
AGING_MEDIUM = 30

# Priority scoring weights
PRIORITY_SCORES = {
    "critical": 100,
    "high": 75,
    "medium": 50,
    "low": 25,
}
HIGH_VALUE_UPLIFT = 20
REPEAT_OFFENDER_UPLIFT = 25
DEADLINE_PROXIMITY_UPLIFT = 30
INVALID_PREDICTION_UPLIFT = 15

# Write-off thresholds (INR)
WRITEOFF_AUTO_THRESHOLD = 5000       # Auto write-off below this
WRITEOFF_ANALYST_THRESHOLD = 50000   # Analyst can approve up to this
WRITEOFF_MANAGER_THRESHOLD = 500000  # Manager approval needed above this

# Dispute deadline (days from creation to dispute with retailer)
DEFAULT_DISPUTE_DEADLINE = 60

# Gemini model (free tier) - fallback chain
GEMINI_MODELS = ["gemini-2.0-flash-lite", "gemini-2.0-flash"]

# Personas
ANALYST = "Deductions Analyst"
MANAGER = "Deductions Manager"

# Demo analyst assignment
DEMO_ANALYST = "D101"

# Predefined users
USERS = {
    "falguni.sharma": {"password": "analyst123", "role": ANALYST, "name": "Falguni Sharma (FS)", "analyst_id": "D101"},
    "arjun.singh": {"password": "analyst123", "role": ANALYST, "name": "Arjun Singh (AS)", "analyst_id": "D102"},
    "deepa.menon": {"password": "manager123", "role": MANAGER, "name": "Deepa Menon", "analyst_id": None},
    "vikram.singh": {"password": "manager123", "role": MANAGER, "name": "Vikram Singh", "analyst_id": None},
}

# Email endpoint
EMAIL_ENDPOINT = "https://send-collection-email-972191003940.us-central1.run.app"
