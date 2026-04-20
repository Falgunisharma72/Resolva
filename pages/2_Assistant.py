"""AI Assistant (Resolva) chat page for dispute management."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
from datetime import datetime
from config import ANALYST, MANAGER, EY_YELLOW, EY_DARK
from assistant.chat_engine import chat_with_resolva
from persistence import save_action_log


def _apply_page_styles():
    st.markdown("""
    <style>
        .assist-header {
            font-size: 22px; font-weight: 600; color: inherit;
            margin: 0 0 4px 0; letter-spacing: -0.3px;
            border-bottom: 2px solid """ + EY_YELLOW + """;
            display: inline-block; padding-bottom: 6px;
        }
        .alert-box {
            background: linear-gradient(135deg, #2d1b4e 0%, #3d2660 100%);
            border: 1px solid rgba(255,230,0,0.15);
            border-left: 4px solid """ + EY_YELLOW + """;
            border-radius: 8px; padding: 18px 22px; margin-bottom: 16px;
        }
        .alert-box p {
            color: #f0e6ff; font-size: 15px; margin: 0; line-height: 1.6;
        }
        .alert-box .alert-label {
            font-size: 13px; font-weight: 600; color: """ + EY_YELLOW + """;
            text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 6px;
        }
        .stButton > button {
            border-radius: 6px; font-weight: 500; font-size: 13px;
            transition: all 0.2s ease;
        }
        .stButton > button:hover {
            transform: translateY(-1px);
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        }
    </style>
    """, unsafe_allow_html=True)


def get_suggested_questions(persona):
    if persona == ANALYST:
        return [
            "Which deductions should I prioritize today?",
            "Show deductions nearing dispute deadline",
            "What is the DDO for my portfolio?",
            "Show missing backup documents",
            "Which deductions should be written off?",
            "Show trade vs non-trade breakdown",
            "What is the win rate by deduction type?",
        ]
    return [
        "What is the total open deduction balance?",
        "Show deduction trends over the past 12 weeks",
        "Which customers account for the most deductions?",
        "How is the team performing on recovery rates?",
        "What is the win rate by deduction type?",
        "Show recovery forecast for next 6 weeks",
        "Which deductions are nearing deadline?",
    ]


def render_assistant():
    st.markdown("""<style>
        [data-testid="stSidebarNav"] { display: none !important; }
        header[data-testid="stHeader"] { display: none !important; }
    </style>""", unsafe_allow_html=True)

    if not st.session_state.get("logged_in"):
        st.warning("Please sign in from the main page.")
        st.page_link("app.py", label="Go to Login")
        return

    from shared_sidebar import render_sidebar, render_back_home_buttons
    render_sidebar()
    render_back_home_buttons()

    data_service = st.session_state.get("data_service")
    if not data_service:
        st.error("Data service not initialized. Please go to the main page first.")
        return

    _apply_page_styles()

    persona = st.session_state.get("persona", ANALYST)
    user_name = st.session_state.get("user_name", "User")
    analyst_id = st.session_state.get("analyst_id")

    # Header
    st.markdown("### 🤖 Resolva — AI Dispute Management Assistant")
    portfolio_text = f" | 📁 Portfolio: {analyst_id}" if analyst_id else ""
    st.caption(f"Logged in as: **{user_name}** ({persona}){portfolio_text}")

    # Initialize state
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "action_log" not in st.session_state:
        from persistence import load_action_log
        st.session_state.action_log = load_action_log()

    # Manager remarks for analyst
    if persona == ANALYST and analyst_id:
        from persistence import get_remarks_for_analyst, mark_remarks_read
        from assistant.chat_engine import _suggest_action_for_remark
        remarks = get_remarks_for_analyst(analyst_id)
        unread = [r for r in remarks if not r.get("read")]
        if unread:
            st.markdown(f"""
            <div class="alert-box" style="border-left-color: #3498DB;">
                <div class="alert-label" style="color: #3498DB;">📋 Manager Remarks ({len(unread)} new)</div>
            </div>
            """, unsafe_allow_html=True)
            for r in reversed(unread[-5:]):
                st.info(f"**{r['manager']}** ({r['timestamp'][:16]}):\n> {r['remark']}")
                suggestion = _suggest_action_for_remark(r['remark'], data_service, analyst_id)
                if suggestion:
                    st.caption(f"💡 **Suggested action:** {suggestion}")
            if st.button("✅ Mark all as read", key="mark_remarks_read"):
                mark_remarks_read(analyst_id)
                st.rerun()

    # Proactive alert: deadline deductions
    if persona == ANALYST and len(st.session_state.messages) == 0:
        deductions = data_service.get_deductions(analyst_filter=analyst_id)
        open_ded = deductions[~deductions["status"].isin(["Approved", "Denied", "Written Off"])]
        urgent = open_ded[(open_ded["days_to_deadline"] > 0) & (open_ded["days_to_deadline"] <= 7)].sort_values("days_to_deadline")
        if len(urgent) > 0:
            top = urgent.iloc[0]
            st.markdown(f"""
            <div class="alert-box">
                <div class="alert-label">Resolva Alert</div>
                <p><strong>{top['customer_name']}</strong> has deduction ({top['deduction_id']})
                with only <strong>{top['days_to_deadline']} days</strong> until dispute deadline
                (₹{top['amount']:,.0f} — {top['deduction_label']}).
                Would you like to review and send denial correspondence?</p>
            </div>
            """, unsafe_allow_html=True)
            col_yes, col_no, col_space = st.columns([1, 1, 3])
            with col_yes:
                if st.button("Review Now", key="proactive_review", type="primary"):
                    st.session_state.pending_question = f"Show deductions for {top['customer_name']}"
                    st.rerun()
            with col_no:
                if st.button("Later", key="proactive_skip"):
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": f"Noted. I'll remind you about {top['customer_name']}'s deadline. How else can I help?"
                    })
                    st.rerun()

    # Suggested questions
    with st.expander("Suggested Questions", expanded=len(st.session_state.messages) == 0):
        questions = get_suggested_questions(persona)
        cols = st.columns(2)
        for i, q in enumerate(questions):
            with cols[i % 2]:
                if st.button(q, key=f"sq_{i}", use_container_width=True):
                    st.session_state.pending_question = q
                    st.rerun()

    # Chat history display
    for msg in st.session_state.messages:
        avatar = "🤖" if msg["role"] == "assistant" else "👤"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])

    # Chat input
    pending = st.session_state.pop("pending_question", None)
    user_input = st.chat_input("Ask Resolva about deductions, disputes, recovery...")
    prompt = pending or user_input

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user", avatar="👤"):
            st.markdown(prompt)

        with st.chat_message("assistant", avatar="🤖"):
            with st.spinner("Resolva is analyzing..."):
                try:
                    response_text, updated_history, action_data = chat_with_resolva(
                        user_message=prompt,
                        conversation_history=st.session_state.chat_history,
                        persona=persona,
                        data_service=data_service,
                        analyst_id=analyst_id,
                    )
                    st.session_state.chat_history = updated_history
                    st.markdown(response_text)
                    st.session_state.messages.append({"role": "assistant", "content": response_text})
                except Exception as e:
                    error_msg = f"Sorry, I encountered an error: {str(e)}"
                    st.error(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})


render_assistant()
