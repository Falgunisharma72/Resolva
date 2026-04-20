"""Tool definitions for the AI assistant's function calling."""

import json
from config import ANALYST, MANAGER

# --- Tool schemas ---

QUERY_DEDUCTIONS = {
    "name": "query_deductions",
    "description": "Fetch deductions with optional filters. Returns deduction details including ID, customer, type, amount, aging, status, validity prediction, and backup document status.",
    "input_schema": {
        "type": "object",
        "properties": {
            "status": {"type": "string", "description": "Filter by status", "enum": ["New", "Open", "Under Research", "Pending Backup", "Correspondence Sent", "Pending Approval", "Escalated"]},
            "min_days_open": {"type": "integer", "description": "Minimum days open to filter"},
            "customer_id": {"type": "string", "description": "Filter by customer ID"},
            "min_amount": {"type": "number", "description": "Minimum deduction amount"},
            "category": {"type": "string", "description": "Filter by category", "enum": ["Trade", "Non-Trade"]},
            "deduction_type": {"type": "string", "description": "Filter by specific deduction type"},
        },
        "required": [],
    },
}

GET_PRIORITY_LIST = {
    "name": "get_priority_list",
    "description": "Get prioritized list of deductions ranked by priority score. Considers aging, deadline proximity, validity prediction, value, and customer risk.",
    "input_schema": {
        "type": "object",
        "properties": {
            "top_n": {"type": "integer", "description": "Number of top priority deductions (default 15)", "default": 15},
        },
        "required": [],
    },
}

QUERY_AGING_DISTRIBUTION = {
    "name": "query_aging_distribution",
    "description": "Get aging bucket summary showing total amounts and deduction counts across 0-30, 31-60, 61-90, and >90 day buckets.",
    "input_schema": {
        "type": "object",
        "properties": {
            "customer_id": {"type": "string", "description": "Optional: filter for a specific customer"},
        },
        "required": [],
    },
}

GET_CUSTOMER_RISK_PROFILE = {
    "name": "get_customer_risk_profile",
    "description": "Get customer risk profiles including deduction frequency, risk level, and contact details.",
    "input_schema": {
        "type": "object",
        "properties": {
            "risk_level": {"type": "string", "description": "Filter by risk level", "enum": ["High", "Medium", "Low"]},
        },
        "required": [],
    },
}

GET_DEDUCTION_SUMMARY = {
    "name": "get_deduction_summary",
    "description": "Get summary of total open deductions, trade vs non-trade split, predicted invalid count, deadline warnings, and missing backup documents.",
    "input_schema": {
        "type": "object",
        "properties": {},
        "required": [],
    },
}

GET_BACKUP_STATUS = {
    "name": "get_backup_status",
    "description": "Get summary of missing backup documents across open deductions — claim copies, PODs, invoices, promo agreements.",
    "input_schema": {
        "type": "object",
        "properties": {},
        "required": [],
    },
}

GET_WIN_RATE_BY_TYPE = {
    "name": "get_win_rate_by_type",
    "description": "Get historical win rate and recovery rate broken down by deduction type. Shows which types are most worth disputing.",
    "input_schema": {
        "type": "object",
        "properties": {},
        "required": [],
    },
}

GET_CUSTOMERS_ABOVE_THRESHOLD = {
    "name": "get_customers_above_threshold",
    "description": "Get customers whose total deduction amount exceeds a threshold.",
    "input_schema": {
        "type": "object",
        "properties": {
            "min_amount": {"type": "number", "description": "Minimum total deduction amount"},
        },
        "required": ["min_amount"],
    },
}

SEND_DENIAL_CORRESPONDENCE = {
    "name": "send_denial_correspondence",
    "description": "Send denial correspondence to a customer for an invalid deduction. Includes supporting documents. ALWAYS confirm with analyst before sending.",
    "input_schema": {
        "type": "object",
        "properties": {
            "customer_id": {"type": "string", "description": "Customer ID"},
            "deduction_id": {"type": "string", "description": "Deduction ID to deny"},
        },
        "required": ["customer_id", "deduction_id"],
    },
}

REQUEST_WRITEOFF = {
    "name": "request_writeoff",
    "description": "Submit a write-off request for a low-value deduction. Requires justification. ALWAYS confirm with analyst.",
    "input_schema": {
        "type": "object",
        "properties": {
            "deduction_id": {"type": "string", "description": "Deduction ID to write off"},
            "reason": {"type": "string", "description": "Justification for write-off"},
        },
        "required": ["deduction_id", "reason"],
    },
}

# Manager-only tools
GET_DEDUCTION_TRENDS = {
    "name": "get_deduction_trends",
    "description": "Get historical open deduction balance trends over the past 12 weeks.",
    "input_schema": {
        "type": "object",
        "properties": {},
        "required": [],
    },
}

GET_TEAM_PERFORMANCE = {
    "name": "get_team_performance",
    "description": "Get team performance KPIs including total accounts, deductions, recovery rates, win rates, and resolution speed per analyst.",
    "input_schema": {
        "type": "object",
        "properties": {},
        "required": [],
    },
}

GET_RECOVERY_FORECAST = {
    "name": "get_recovery_forecast",
    "description": "Get predicted recovery forecast for the next 6 weeks based on validity predictions and aging probabilities.",
    "input_schema": {
        "type": "object",
        "properties": {
            "weeks": {"type": "integer", "description": "Number of weeks to forecast (default 6)", "default": 6},
        },
        "required": [],
    },
}


def get_tools_for_persona(persona):
    common_tools = [
        QUERY_DEDUCTIONS, GET_PRIORITY_LIST, QUERY_AGING_DISTRIBUTION,
        GET_CUSTOMER_RISK_PROFILE, GET_DEDUCTION_SUMMARY, GET_BACKUP_STATUS,
        GET_WIN_RATE_BY_TYPE, GET_CUSTOMERS_ABOVE_THRESHOLD, GET_RECOVERY_FORECAST,
    ]
    if persona == ANALYST:
        return common_tools + [SEND_DENIAL_CORRESPONDENCE, REQUEST_WRITEOFF]
    elif persona == MANAGER:
        return common_tools + [GET_DEDUCTION_TRENDS, GET_TEAM_PERFORMANCE]
    return common_tools


def execute_tool(tool_name, tool_input, data_service, persona, analyst_id=None):
    analyst_filter = analyst_id if persona == ANALYST else None

    if tool_name == "query_deductions":
        df = data_service.get_deductions(
            analyst_filter=analyst_filter,
            status=tool_input.get("status"),
            min_days_open=tool_input.get("min_days_open"),
            customer_id=tool_input.get("customer_id"),
            min_amount=tool_input.get("min_amount"),
            category=tool_input.get("category"),
            deduction_type=tool_input.get("deduction_type"),
        )
        return df.to_json(orient="records", indent=2)

    elif tool_name == "get_priority_list":
        df = data_service.get_priority_deductions(
            analyst_filter=analyst_filter,
            top_n=tool_input.get("top_n", 15),
        )
        cols = ["deduction_id", "customer_name", "deduction_label", "amount", "days_open",
                "days_to_deadline", "status", "predicted_valid", "validity_score", "priority_score", "priority"]
        available_cols = [c for c in cols if c in df.columns]
        return df[available_cols].to_json(orient="records", indent=2)

    elif tool_name == "query_aging_distribution":
        df = data_service.get_aging_summary(
            customer_id=tool_input.get("customer_id"),
            analyst_filter=analyst_filter,
        )
        return df.to_json(orient="records", indent=2)

    elif tool_name == "get_customer_risk_profile":
        df = data_service.get_customers(
            risk_level=tool_input.get("risk_level"),
            analyst_filter=analyst_filter,
        )
        return df.to_json(orient="records", indent=2)

    elif tool_name == "get_deduction_summary":
        summary = data_service.get_overdue_summary(analyst_filter=analyst_filter)
        return json.dumps(summary, indent=2)

    elif tool_name == "get_backup_status":
        status = data_service.get_backup_status_summary(analyst_filter=analyst_filter)
        return json.dumps(status, indent=2)

    elif tool_name == "get_win_rate_by_type":
        df = data_service.get_win_rate_by_type()
        return df.to_json(orient="records", indent=2)

    elif tool_name == "get_customers_above_threshold":
        df = data_service.get_customers_above_threshold(
            min_amount=tool_input["min_amount"],
            analyst_filter=analyst_filter,
        )
        return df.to_json(orient="records", indent=2)

    elif tool_name == "get_recovery_forecast":
        df = data_service.get_recovery_forecast(weeks=tool_input.get("weeks", 6))
        return df.to_json(orient="records", indent=2)

    elif tool_name == "get_deduction_trends":
        df = data_service.get_deduction_trends()
        return df.to_json(orient="records", indent=2)

    elif tool_name == "get_team_performance":
        df = data_service.get_analyst_performance()
        return df.to_json(orient="records", indent=2)

    elif tool_name == "send_denial_correspondence":
        return json.dumps({
            "action": "send_denial",
            "customer_id": tool_input["customer_id"],
            "deduction_id": tool_input["deduction_id"],
            "status": "pending_confirmation",
            "message": "Denial correspondence drafted. Awaiting analyst confirmation to send."
        })

    elif tool_name == "request_writeoff":
        return json.dumps({
            "action": "request_writeoff",
            "deduction_id": tool_input["deduction_id"],
            "reason": tool_input.get("reason", ""),
            "status": "pending_confirmation",
            "message": "Write-off request prepared. Awaiting analyst confirmation."
        })

    return json.dumps({"error": f"Unknown tool: {tool_name}"})
