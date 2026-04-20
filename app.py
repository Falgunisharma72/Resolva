"""
Resolva - AI Dispute/Deductions Management Assistant for EY
Main entry point with login, dark/light mode, and role-based routing.
"""

import streamlit as st
import sys
import os
import base64
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import (
    ANALYST, MANAGER, USERS, EY_YELLOW, EY_DARK, EY_BG, EY_WHITE,
    DARK_BG, DARK_CARD, DARK_TEXT
)
from persistence import load_action_log, save_action_log, load_email_counter, save_email_counter

st.set_page_config(
    page_title="Resolva — Dispute Management | EY",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data
def _get_ey_logo_b64():
    logo_path = os.path.join(os.path.dirname(__file__), "EY-LOGO-800X800-768x768.gif")
    if not os.path.exists(logo_path):
        logo_path = os.path.join(os.path.dirname(__file__), "assets", "ey_logo.gif")
    with open(logo_path, "rb") as f:
        return base64.b64encode(f.read()).decode()


def get_theme():
    return st.session_state.get("theme", "dark")

def get_colors():
    if get_theme() == "dark":
        return {
            "bg": "#1a0a2e", "card": "#2d1b4e", "text": "#f0e6ff",
            "sidebar_bg": "#1a0a2e", "accent": EY_YELLOW,
            "card_shadow": "rgba(0,0,0,0.5)", "metric_bg": "#2d1b4e",
            "text_muted": "#b8a9d4", "border": "rgba(255,255,255,0.10)",
            "hover_card": "#3d2660", "gradient_start": "#1a0a2e", "gradient_end": "#2d1b4e",
            "input_bg": "#1e0f35", "success": "#2ea043", "danger": "#f85149",
            "warning": "#d29922", "info": "#a78bfa",
        }
    return {
        "bg": "#f3eeff", "card": "#ffffff", "text": "#1f1235",
        "sidebar_bg": "#2d1b4e", "accent": EY_YELLOW,
        "card_shadow": "rgba(80,40,120,0.10)", "metric_bg": "#ffffff",
        "text_muted": "#6b5b7b", "border": "rgba(80,40,120,0.12)",
        "hover_card": "#ede4ff", "gradient_start": "#ffffff", "gradient_end": "#f3eeff",
        "input_bg": "#ffffff", "success": "#1a7f37", "danger": "#cf222e",
        "warning": "#9a6700", "info": "#7c3aed",
    }


def apply_theme():
    c = get_colors()
    st.markdown(f"""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;0,9..40,600;0,9..40,700;1,9..40,400&display=swap');

        .stApp {{ background-color: {c['bg']}; font-family: 'DM Sans', -apple-system, sans-serif; }}
        [data-testid="stSidebar"] {{ background: linear-gradient(180deg, #2d1b4e 0%, #1a0a2e 50%, #0f0620 100%); }}
        [data-testid="stSidebar"] * {{ color: #e6edf3 !important; }}
        [data-testid="stSidebarNav"] {{ display: none !important; }}
        section[data-testid="stSidebar"] > div > div:first-child > ul {{ display: none !important; }}
        header[data-testid="stHeader"] {{ display: none !important; }}
        p, span, div, label {{ font-family: 'DM Sans', -apple-system, sans-serif; color: {c['text']}; font-size: 17px; }}
        h1, h2, h3, h4, h5, h6 {{ font-family: 'DM Sans', -apple-system, sans-serif; color: {c['text']} !important; }}
        h1 {{ font-size: 36px !important; }}
        h2 {{ font-size: 30px !important; }}
        h3 {{ font-size: 24px !important; }}
        h4 {{ font-size: 20px !important; }}
        .stMetric label {{ font-size: 15px !important; }}
        .stMetric [data-testid="stMetricValue"] {{ font-size: 26px !important; }}
        .stCaption, .stCaption p {{ font-size: 14px !important; }}
        .stButton > button {{ font-size: 15px !important; }}

        .stTextInput input, .stSelectbox select, .stTextArea textarea {{
            background-color: {c['input_bg']} !important;
            color: {c['text']} !important;
            border: 1px solid {c['border']} !important;
        }}
        [data-baseweb="input"] {{ background-color: {c['input_bg']} !important; }}
        [data-baseweb="input"] input {{ background-color: {c['input_bg']} !important; color: {c['text']} !important; }}
        [data-baseweb="base-input"] {{ background-color: {c['input_bg']} !important; }}
        [data-baseweb="select"] {{ background-color: {c['input_bg']} !important; }}
        .stSelectbox [data-baseweb="select"] > div {{ background-color: {c['input_bg']} !important; color: {c['text']} !important; }}

        .hero-header {{
            background: linear-gradient(135deg, #2E2E38 0%, #1a1a2e 60%, #0d1117 100%);
            padding: 28px 36px; border-radius: 16px; margin-bottom: 28px;
            border: 1px solid rgba(255,230,0,0.15);
            position: relative; overflow: hidden;
        }}
        .hero-header::before {{
            content: ''; position: absolute; top: 0; left: 0; right: 0; height: 3px;
            background: linear-gradient(90deg, {EY_YELLOW}, #e6cf00, {EY_YELLOW});
        }}
        .hero-header h1 {{ color: {EY_YELLOW} !important; margin: 0; font-size: 30px; font-weight: 700; letter-spacing: -0.5px; }}
        .hero-header p {{ color: #b8a9d4 !important; margin: 8px 0 0 0; font-size: 16px; }}

        .stMetric {{
            background: {c['metric_bg']}; padding: 18px 20px;
            border-radius: 12px; box-shadow: 0 1px 3px {c['card_shadow']};
            border: 1px solid {c['border']};
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        }}
        .stMetric:hover {{
            transform: translateY(-4px);
            box-shadow: 0 12px 24px {c['card_shadow']};
            border-color: rgba(255,230,0,0.3);
        }}

        .nav-card {{
            background: {c['card']}; padding: 28px; border-radius: 14px;
            box-shadow: 0 2px 8px {c['card_shadow']}; min-height: 170px;
            border: 1px solid {c['border']};
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            position: relative; overflow: hidden;
        }}
        .nav-card::before {{
            content: ''; position: absolute; top: 0; left: 0; width: 4px; height: 100%;
            background: {EY_YELLOW}; transition: width 0.3s ease;
        }}
        .nav-card:hover {{
            transform: translateY(-6px);
            box-shadow: 0 16px 40px {c['card_shadow']};
            border-color: rgba(255,230,0,0.25);
        }}
        .nav-card:hover::before {{ width: 6px; }}
        .nav-card h4 {{ color: {c['text']} !important; margin: 0 0 10px 0; font-size: 20px; font-weight: 600; }}
        .nav-card p {{ color: {c['text_muted']} !important; font-size: 15px; line-height: 1.6; }}
        .nav-card .nav-icon {{ font-size: 32px; margin-bottom: 12px; display: block; }}

        .section-header {{
            font-size: 22px; font-weight: 700; color: {c['text']} !important;
            margin: 12px 0 18px 0; padding-bottom: 10px;
            border-bottom: 3px solid {EY_YELLOW}; display: inline-block;
        }}

        .stButton > button {{
            border-radius: 8px; font-weight: 600; font-size: 13px;
            transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
            letter-spacing: 0.3px; padding: 8px 20px;
        }}
        .stButton > button:hover {{
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(0,0,0,0.15);
        }}

        .quick-stat {{
            background: {c['card']}; border-radius: 12px; padding: 16px 20px;
            border: 1px solid {c['border']}; text-align: center;
            transition: all 0.3s ease;
        }}
        .quick-stat:hover {{ transform: scale(1.02); box-shadow: 0 8px 24px {c['card_shadow']}; }}
        .quick-stat .stat-value {{ font-size: 32px; font-weight: 700; color: {c['text']}; }}
        .quick-stat .stat-label {{ font-size: 14px; color: {c['text_muted']}; margin-top: 4px; text-transform: uppercase; letter-spacing: 0.5px; }}
    </style>
    """, unsafe_allow_html=True)


def show_toast(message, toast_type="success"):
    colors = {"success": "#059669", "warning": "#d97706", "error": "#dc2626", "info": "#2563eb"}
    bg = colors.get(toast_type, "#059669")
    st.markdown(f"""
    <div style="position: fixed; top: 24px; right: 24px; z-index: 9999;
         color: white; padding: 18px 28px; border-radius: 12px;
         box-shadow: 0 8px 32px rgba(0,0,0,0.3);
         animation: slideIn 0.5s cubic-bezier(0.4, 0, 0.2, 1), fadeOut 0.5s ease 4s forwards;
         font-size: 14px; max-width: 400px; font-weight: 500;
         background: {bg}; backdrop-filter: blur(10px);">
        {message}
    </div>
    <style>
        @keyframes slideIn {{ from {{ transform: translateX(120%); opacity: 0; }} to {{ transform: translateX(0); opacity: 1; }} }}
        @keyframes fadeOut {{ from {{ opacity: 1; }} to {{ opacity: 0; }} }}
    </style>
    """, unsafe_allow_html=True)


# ─── Login Page ───
def render_login():
    apply_theme()
    c = get_colors()

    st.markdown(f"""
    <style>
        [data-testid="stSidebar"] {{ display: none !important; }}
        [data-testid="stMainBlockContainer"] {{
            max-width: 440px !important;
            margin: 0 auto !important;
        }}
    </style>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <div style="text-align: center; margin-top: 60px;">
        <img src="data:image/gif;base64,{_get_ey_logo_b64()}"
             style="width: 80px; height: 80px; border-radius: 16px; margin-bottom: 12px;
                    box-shadow: 0 8px 32px rgba(0,0,0,0.3);
                    border: 2px solid rgba(255,230,0,0.2);" alt="EY">
        <h1 style="color: {EY_YELLOW} !important; font-size: 44px; margin: 0; font-weight: 800; letter-spacing: 0.5px;">
            Resolva
        </h1>
        <p style="color: {c['text_muted']}; font-size: 14px; margin-top: 6px; font-weight: 400;">
            AI-Powered Dispute Management &nbsp;·&nbsp; EY Finance Operations
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height: 24px;'></div>", unsafe_allow_html=True)

    st.markdown(f"""
    <div style="background: {c['card']}; padding: 28px 24px 8px 24px; border-radius: 14px;
         box-shadow: 0 4px 24px {c['card_shadow']};
         border: 1px solid {c['border']}; position: relative; overflow: hidden;">
        <div style="position: absolute; top: 0; left: 0; right: 0; height: 3px;
             background: linear-gradient(90deg, {EY_YELLOW}, #e6cf00, {EY_YELLOW});"></div>
        <h3 style="color: {c['text']} !important; text-align: center; margin-bottom: 2px; font-size: 18px; font-weight: 700;">
            Sign In
        </h3>
        <p style="color: {c['text_muted']}; text-align: center; font-size: 12px; margin-bottom: 16px;">
            Access the dispute management portal
        </p>
    </div>
    """, unsafe_allow_html=True)

    username = st.text_input("Username", placeholder="Enter your username")
    password = st.text_input("Password", type="password", placeholder="Enter password")

    if st.button("Sign In", use_container_width=True, type="primary"):
        if username in USERS and USERS[username]["password"] == password:
            user = USERS[username]
            st.session_state.logged_in = True
            st.session_state.show_splash = True
            st.session_state.persona = user["role"]
            st.session_state.user_name = user["name"]
            st.session_state.analyst_id = user.get("analyst_id")
            # Initialize data service
            from data.data_service import DataService
            st.session_state.data_service = DataService()
            st.rerun()
        else:
            st.error("Invalid credentials. Try: falguni.sharma / analyst123 or deepa.menon / manager123")

    st.markdown(f"""
    <div style="text-align: center; margin-top: 20px; font-size: 11px; color: {c['text_muted']};">
        <strong>Demo Credentials:</strong><br>
        Analyst: falguni.sharma / analyst123<br>
        Manager: deepa.menon / manager123
    </div>
    """, unsafe_allow_html=True)


def _home_log_action(action_type, deduction_id, customer, amount, detail="", **extra):
    """Log an action from the home page deadline alerts."""
    if "action_log" not in st.session_state:
        st.session_state.action_log = load_action_log()
    entry = {
        "type": action_type,
        "deduction_id": deduction_id,
        "customer": customer,
        "amount": amount,
        "detail": detail,
        "timestamp": datetime.now().isoformat(),
        **extra,
    }
    st.session_state.action_log.append(entry)
    save_action_log(st.session_state.action_log)
    return entry


# ─── Home Page (post login) ───
def render_home():
    apply_theme()
    c = get_colors()

    from shared_sidebar import render_sidebar
    render_sidebar()

    # Show toast if action was taken
    if st.session_state.get("home_toast"):
        show_toast(st.session_state.home_toast, "success")
        st.session_state.home_toast = None

    persona = st.session_state.get("persona", ANALYST)
    user_name = st.session_state.get("user_name", "User")
    analyst_id = st.session_state.get("analyst_id")
    data_service = st.session_state.get("data_service")

    # Splash animation
    if st.session_state.get("show_splash"):
        st.session_state.show_splash = False

    # Hero header
    time_greeting = "Good morning" if datetime.now().hour < 12 else "Good afternoon" if datetime.now().hour < 17 else "Good evening"
    role_label = "Deductions Analyst" if persona == ANALYST else "Deductions Manager"

    st.markdown(f"""
    <div class="hero-header">
        <h1>⚖️ {time_greeting}, {user_name.split('(')[0].strip()}</h1>
        <p>{role_label} · Resolva AI Dispute Management · EY Finance Operations</p>
    </div>
    """, unsafe_allow_html=True)

    # Quick stats
    if data_service:
        summary = data_service.get_overdue_summary(
            analyst_filter=analyst_id if persona == ANALYST else None
        )
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            label = "💰 My Open" if persona == ANALYST else "💰 Total Open"
            st.metric(label, f"₹{summary['total_open_amount']:,.0f}")
        with col2:
            st.metric("📄 Open Deductions", summary["total_open_deductions"])
        with col3:
            st.metric("🔴 Critical (>90d)", summary["critical_count"])
        with col4:
            st.metric("⚠️ Nearing Deadline", summary["nearing_deadline"])
        with col5:
            st.metric("❌ Predicted Invalid", summary["predicted_invalid_count"])

    # Deadline alerts section
    if data_service:
        deductions = data_service.get_deductions(
            analyst_filter=analyst_id if persona == ANALYST else None
        )
        open_ded = deductions[~deductions["status"].isin(["Approved", "Denied", "Written Off"])]
        urgent = open_ded[(open_ded["days_to_deadline"] > 0) & (open_ded["days_to_deadline"] <= 7)].sort_values("days_to_deadline")

        if len(urgent) > 0:
            st.divider()
            st.markdown('<div class="section-header">⚠️ Deadline Alerts</div>', unsafe_allow_html=True)
            st.caption(f"**{len(urgent)} deductions** expiring within 7 days — act now or lose the right to dispute")

            customers = data_service.get_customers(analyst_filter=analyst_id if persona == ANALYST else None)

            for idx, (_, row) in enumerate(urgent.head(8).iterrows()):
                ded_id = row["deduction_id"]
                safe_key = f"home_{ded_id}".replace("-", "_")

                # Determine recommended action based on validity + docs
                if not row["predicted_valid"]:
                    if row["has_claim_copy"] and row["has_invoice_copy"]:
                        rec_action = "Send denial correspondence with attached proof"
                        rec_icon = "📧"
                        btn_label = "Send Denial"
                        btn_action = "deny"
                    else:
                        missing = []
                        if not row["has_claim_copy"]: missing.append("claim copy")
                        if not row["has_invoice_copy"]: missing.append("invoice")
                        if row["deduction_type"] in ("shortage", "damage") and not row["has_pod"]: missing.append("POD")
                        rec_action = f"Gather missing docs ({', '.join(missing)}) then deny"
                        rec_icon = "📎"
                        btn_label = "Log Research"
                        btn_action = "research"
                else:
                    if row["amount"] < 5000:
                        rec_action = "Low value + predicted valid — write off to save time"
                        rec_icon = "💸"
                        btn_label = "Write Off"
                        btn_action = "writeoff"
                    else:
                        rec_action = "Predicted valid — approve credit memo before deadline"
                        rec_icon = "✅"
                        btn_label = "Approve"
                        btn_action = "approve"

                # Alert card with action
                urgency_color = "#E74C3C" if row["days_to_deadline"] <= 3 else "#E67E22"

                col_info, col_action_rec, col_btn = st.columns([4, 3, 2])

                with col_info:
                    st.markdown(
                        f"<div style='background: #2d1b4e; border-left: 4px solid {urgency_color}; "
                        f"border-radius: 8px; padding: 14px 18px; border: 1px solid rgba(255,255,255,0.08);'>"
                        f"<div style='font-size: 16px; font-weight: 600; color: #f0e6ff;'>"
                        f"{ded_id} — {row['customer_name']}</div>"
                        f"<div style='font-size: 14px; color: #b8a9d4; margin-top: 4px;'>"
                        f"₹{row['amount']:,.0f} · {row['deduction_label']} · "
                        f"<span style='color: {urgency_color}; font-weight: 700;'>{row['days_to_deadline']}d left</span>"
                        f"</div></div>",
                        unsafe_allow_html=True
                    )

                with col_action_rec:
                    st.markdown(
                        f"<div style='background: #2d1b4e; border-radius: 8px; padding: 14px 18px; "
                        f"border: 1px solid rgba(255,230,0,0.12); height: 100%;'>"
                        f"<div style='font-size: 12px; color: {EY_YELLOW}; font-weight: 600; "
                        f"text-transform: uppercase; letter-spacing: 0.5px;'>Recommended Action</div>"
                        f"<div style='font-size: 14px; color: #f0e6ff; margin-top: 6px;'>"
                        f"{rec_icon} {rec_action}</div>"
                        f"</div>",
                        unsafe_allow_html=True
                    )

                with col_btn:
                    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
                    if st.button(f"{rec_icon} {btn_label}", key=f"home_act_{safe_key}", use_container_width=True, type="primary"):
                        if btn_action == "deny":
                            # Send denial email
                            cust_info = customers[customers["customer_id"] == row["customer_id"]]
                            cust_email = cust_info.iloc[0]["email"] if not cust_info.empty else "faaalguniii10@gmail.com"
                            from actions.email_sender import send_denial_email
                            result = send_denial_email(
                                customer_email=cust_email,
                                customer_name=row["customer_name"],
                                deduction_id=ded_id,
                                amount=row["amount"],
                                deduction_type=row["deduction_label"],
                                days_open=row["days_open"],
                                reason_code=row["reason_code"],
                                supporting_docs={"pod": row.get("has_pod", False), "invoice": row.get("has_invoice_copy", False)},
                            )
                            _home_log_action("denial", ded_id, row["customer_name"], row["amount"],
                                             f"Denial sent to {cust_email} | {row['deduction_label']} | From deadline alert",
                                             deduction_type=row["deduction_label"], email=cust_email, result=result.get("status", "sent"))
                            st.session_state.home_toast = f"Denial sent for {ded_id} to {row['customer_name']}"
                            st.rerun()
                        elif btn_action == "approve":
                            _home_log_action("approval", ded_id, row["customer_name"], row["amount"],
                                             f"Approved as valid | {row['deduction_label']} | Credit memo issued | From deadline alert",
                                             deduction_type=row["deduction_label"])
                            st.session_state.home_toast = f"Deduction {ded_id} approved — credit memo issued"
                            st.rerun()
                        elif btn_action == "writeoff":
                            _home_log_action("writeoff", ded_id, row["customer_name"], row["amount"],
                                             f"Write-off | Low value + predicted valid | From deadline alert",
                                             reason="Low value — predicted valid, deadline imminent", status="pending")
                            st.session_state.home_toast = f"Write-off requested for {ded_id}"
                            st.rerun()
                        elif btn_action == "research":
                            _home_log_action("research", ded_id, row["customer_name"], row["amount"],
                                             f"Research needed — missing backup docs | {row['deduction_label']} | From deadline alert")
                            st.session_state.home_toast = f"Research task logged for {ded_id} — gather missing docs"
                            st.rerun()

                st.markdown("")  # spacing

        else:
            st.divider()
            st.success("No urgent deadline alerts. All deductions have comfortable dispute windows.")


# ─── Main Router ───
if not st.session_state.get("logged_in"):
    render_login()
else:
    render_home()
