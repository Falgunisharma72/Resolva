"""Action log page — tracks denial correspondence, approvals, write-offs, and research notes."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
import pandas as pd
from config import ANALYST, MANAGER, EY_YELLOW, EY_DARK


def _apply_page_styles():
    st.markdown("""
    <style>
        .log-card {
            padding: 14px 18px; border-radius: 8px; margin-bottom: 8px;
            border-left: 4px solid #3498DB;
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }
        .log-card:hover {
            transform: translateX(3px);
            box-shadow: 0 2px 12px rgba(0,0,0,0.15);
        }
        .log-card.denial-sent {
            background: rgba(231, 76, 60, 0.08);
            border-left-color: #E74C3C;
        }
        .log-card.approval {
            background: rgba(46, 204, 113, 0.08);
            border-left-color: #2ECC71;
        }
        .log-card.writeoff-pending {
            background: rgba(241, 196, 15, 0.08);
            border-left-color: #F1C40F;
        }
        .log-card.writeoff-approved {
            background: rgba(230, 126, 34, 0.08);
            border-left-color: #E67E22;
        }
        .log-card.research {
            background: rgba(52, 152, 219, 0.08);
            border-left-color: #3498DB;
        }
        .log-card .log-title {
            font-size: 16px; font-weight: 600; color: #f0e6ff;
        }
        .log-card .log-detail {
            font-size: 14px; color: #b8a9d4; margin-top: 4px; line-height: 1.5;
        }
        .log-card .log-timestamp {
            font-size: 13px; color: #8070a0; margin-top: 4px;
        }
        .stMetric {
            transition: transform 0.2s ease, box-shadow 0.2s ease;
            border: 1px solid rgba(0,0,0,0.06); border-radius: 8px;
        }
        .stMetric:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 16px rgba(0,0,0,0.12);
        }
    </style>
    """, unsafe_allow_html=True)


def render_action_log():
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

    _apply_page_styles()

    persona = st.session_state.get("persona", ANALYST)
    user_name = st.session_state.get("user_name", "User")

    st.markdown("### 📋 Action Log")
    st.caption(f"Viewing as: **{user_name}** ({persona})")

    if "action_log" not in st.session_state:
        from persistence import load_action_log
        st.session_state.action_log = load_action_log()
    action_log = st.session_state.get("action_log", [])

    if not action_log:
        st.info("No actions taken yet. Go to the **Deductions** page to take actions on individual deductions.")
        return

    df = pd.DataFrame(action_log)

    # Summary metrics
    denials = df[df["type"] == "denial"] if "type" in df.columns else pd.DataFrame()
    approvals = df[df["type"] == "approval"] if "type" in df.columns else pd.DataFrame()
    writeoffs = df[df["type"] == "writeoff"] if "type" in df.columns else pd.DataFrame()
    research = df[df["type"] == "research"] if "type" in df.columns else pd.DataFrame()

    denial_amount = pd.to_numeric(denials["amount"], errors="coerce").sum() if not denials.empty else 0
    approval_amount = pd.to_numeric(approvals["amount"], errors="coerce").sum() if not approvals.empty else 0
    writeoff_amount = pd.to_numeric(writeoffs["amount"], errors="coerce").sum() if not writeoffs.empty else 0

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("📧 Denials Sent", len(denials))
    with col2:
        st.metric("✅ Approved", len(approvals))
    with col3:
        st.metric("💸 Write-offs", len(writeoffs))
    with col4:
        st.metric("📝 Research Notes", len(research))
    with col5:
        st.metric("💰 Total Denied", f"₹{denial_amount:,.0f}")

    st.divider()

    # Tabs
    tab_all, tab_denials, tab_approvals, tab_writeoffs, tab_research = st.tabs(
        ["All Actions", "Denials", "Approvals", "Write-offs", "Research Notes"]
    )

    with tab_all:
        _render_log_entries(df)

    with tab_denials:
        if denials.empty:
            st.info("No denial correspondence sent yet. Go to **Deductions** and click **Send Denial** on any predicted-invalid deduction.")
        else:
            _render_log_entries(denials)

    with tab_approvals:
        if approvals.empty:
            st.info("No deductions approved yet. Go to **Deductions** and click **Approve Valid** on predicted-valid deductions.")
        else:
            _render_log_entries(approvals)

    with tab_writeoffs:
        if writeoffs.empty:
            st.info("No write-off requests yet. Go to **Deductions** and click **Write Off** on low-value items.")
        else:
            _render_log_entries(writeoffs)

            # Manager: approve/reject pending write-offs
            if persona == MANAGER:
                pending = writeoffs[writeoffs.get("status", pd.Series(dtype=str)) == "pending"] if "status" in writeoffs.columns else pd.DataFrame()
                if not pending.empty:
                    st.divider()
                    st.markdown("**Pending Approvals (Manager)**")
                    for i, (_, row) in enumerate(pending.iterrows()):
                        st.warning(
                            f"**{row.get('deduction_id', '')}** — {row.get('customer', '')} — "
                            f"₹{row.get('amount', 0):,.0f} — {row.get('reason', '')}"
                        )
                        mc1, mc2 = st.columns(2)
                        with mc1:
                            if st.button("Approve", key=f"mgr_approve_{i}", type="primary"):
                                # Update the log entry status
                                for entry in st.session_state.action_log:
                                    if (entry.get("deduction_id") == row.get("deduction_id")
                                            and entry.get("type") == "writeoff"
                                            and entry.get("status") == "pending"):
                                        entry["status"] = "approved"
                                        entry["approved_by"] = user_name
                                        break
                                from persistence import save_action_log
                                save_action_log(st.session_state.action_log)
                                st.rerun()
                        with mc2:
                            if st.button("Reject", key=f"mgr_reject_{i}"):
                                for entry in st.session_state.action_log:
                                    if (entry.get("deduction_id") == row.get("deduction_id")
                                            and entry.get("type") == "writeoff"
                                            and entry.get("status") == "pending"):
                                        entry["status"] = "rejected"
                                        entry["rejected_by"] = user_name
                                        break
                                from persistence import save_action_log
                                save_action_log(st.session_state.action_log)
                                st.rerun()

    with tab_research:
        if research.empty:
            st.info("No research notes yet. Go to **Deductions** and click **Add Note** to log research activity.")
        else:
            _render_log_entries(research)

    st.divider()
    if st.button("Clear All Logs"):
        st.session_state.action_log = []
        from persistence import save_action_log
        save_action_log([])
        st.rerun()


def _render_log_entries(df):
    """Render log entries in reverse chronological order."""
    for i in range(len(df) - 1, -1, -1):
        row = df.iloc[i]
        action_type = row.get("type", "unknown")
        customer = row.get("customer", "Unknown")
        ded_id = row.get("deduction_id", "")
        amount = row.get("amount", 0)
        detail = row.get("detail", "")
        timestamp = row.get("timestamp", "")

        # Card class and title based on type
        if action_type == "denial":
            card_class = "denial-sent"
            icon = "📧"
            title = f"Denial Sent — {customer} — {ded_id}"
        elif action_type == "approval":
            card_class = "approval"
            icon = "✅"
            title = f"Approved (Valid) — {customer} — {ded_id}"
        elif action_type == "writeoff":
            status = row.get("status", "pending")
            if status == "approved":
                card_class = "writeoff-approved"
                icon = "💸"
                title = f"Write-off Approved — {customer} — {ded_id}"
            elif status == "rejected":
                card_class = "denial-sent"
                icon = "🚫"
                title = f"Write-off Rejected — {customer} — {ded_id}"
            else:
                card_class = "writeoff-pending"
                icon = "⏳"
                title = f"Write-off Pending — {customer} — {ded_id}"
        elif action_type == "research":
            card_class = "research"
            icon = "📝"
            title = f"Research Note — {customer} — {ded_id}"
        else:
            card_class = "research"
            icon = "📋"
            title = f"{action_type.title()} — {customer} — {ded_id}"

        amount_str = f"₹{amount:,.0f} | " if amount else ""

        st.markdown(f"""
        <div class="log-card {card_class}">
            <div class="log-title">{icon} {title}</div>
            <div class="log-detail">{amount_str}{detail}</div>
            <div class="log-timestamp">{timestamp}</div>
        </div>
        """, unsafe_allow_html=True)


render_action_log()
