"""Simple JSON file persistence for action logs, email counters, and manager remarks."""

import json
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
ACTION_LOG_FILE = os.path.join(DATA_DIR, "action_log.json")
EMAIL_COUNTER_FILE = os.path.join(DATA_DIR, "email_counter.json")


def _ensure_dir():
    os.makedirs(DATA_DIR, exist_ok=True)


def load_action_log():
    try:
        with open(ACTION_LOG_FILE, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_action_log(action_log):
    _ensure_dir()
    with open(ACTION_LOG_FILE, "w") as f:
        json.dump(action_log, f, indent=2, default=str)


def load_email_counter():
    try:
        with open(EMAIL_COUNTER_FILE, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_email_counter(counter):
    _ensure_dir()
    with open(EMAIL_COUNTER_FILE, "w") as f:
        json.dump(counter, f, indent=2)


# ── Manager Remarks ──
REMARKS_FILE = os.path.join(DATA_DIR, "manager_remarks.json")


def load_remarks():
    try:
        with open(REMARKS_FILE, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_remarks(remarks):
    _ensure_dir()
    with open(REMARKS_FILE, "w") as f:
        json.dump(remarks, f, indent=2, default=str)


def add_remark(manager_name, analyst_id, analyst_name, remark_text):
    from datetime import datetime
    remarks = load_remarks()
    remarks.append({
        "manager": manager_name,
        "analyst_id": analyst_id,
        "analyst_name": analyst_name,
        "remark": remark_text,
        "timestamp": datetime.now().isoformat(),
        "read": False,
    })
    save_remarks(remarks)
    return remarks


def get_remarks_for_analyst(analyst_id):
    remarks = load_remarks()
    return [r for r in remarks if r.get("analyst_id") == analyst_id]


def mark_remarks_read(analyst_id):
    remarks = load_remarks()
    for r in remarks:
        if r.get("analyst_id") == analyst_id:
            r["read"] = True
    save_remarks(remarks)
    return remarks


# ── Write-off Requests ──
WRITEOFF_FILE = os.path.join(DATA_DIR, "writeoff_requests.json")


def load_writeoff_requests():
    try:
        with open(WRITEOFF_FILE, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_writeoff_requests(requests):
    _ensure_dir()
    with open(WRITEOFF_FILE, "w") as f:
        json.dump(requests, f, indent=2, default=str)


def add_writeoff_request(analyst_name, analyst_id, deduction_id, customer_name,
                         amount, reason, days_open):
    from datetime import datetime
    requests = load_writeoff_requests()
    entry = {
        "analyst": analyst_name,
        "analyst_id": analyst_id,
        "deduction_id": deduction_id,
        "customer_name": customer_name,
        "amount": amount,
        "reason": reason,
        "days_open": days_open,
        "timestamp": datetime.now().isoformat(),
        "status": "pending",
    }
    requests.append(entry)
    save_writeoff_requests(requests)
    return entry
