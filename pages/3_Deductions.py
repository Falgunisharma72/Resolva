"""Deductions page — grouped by customer with action buttons that actually work."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
import pandas as pd
from datetime import datetime
from config import ANALYST, MANAGER, EY_YELLOW, EY_DARK, WRITEOFF_ANALYST_THRESHOLD


def _apply_page_styles():
    st.markdown("""
    <style>
        .ded-sub-card {
            padding: 14px 20px; border-radius: 8px; margin: 6px 0;
            border: 1px solid rgba(255,255,255,0.08);
            background: #1e0f35;
        }
        .urgency-critical { border-left: 5px solid #E74C3C; }
        .urgency-high { border-left: 5px solid #E67E22; }
        .urgency-medium { border-left: 5px solid #F1C40F; }
        .urgency-low { border-left: 5px solid #2ECC71; }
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


def _get_urgency_class(days):
    if days > 90: return "urgency-critical"
    elif days > 60: return "urgency-high"
    elif days > 30: return "urgency-medium"
    return "urgency-low"


def _get_urgency_label(days):
    if days > 90: return "🔴 Critical"
    elif days > 60: return "🟠 High"
    elif days > 30: return "🟡 Medium"
    return "🟢 Low"


def _log_action(action_type, deduction_id, customer, amount, detail="", **extra):
    """Append to session action log and persist to disk."""
    from persistence import save_action_log
    if "action_log" not in st.session_state:
        from persistence import load_action_log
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


def _show_toast(message, toast_type="success"):
    colors = {"success": "#2ECC71", "warning": "#E67E22", "error": "#E74C3C", "info": "#3498DB"}
    bg = colors.get(toast_type, "#2ECC71")
    st.markdown(f"""
    <div style="position: fixed; top: 20px; right: 20px; z-index: 9999;
         background: {bg}; color: white; padding: 16px 24px;
         border-radius: 8px; box-shadow: 0 4px 20px rgba(0,0,0,0.25);
         animation: slideIn 0.4s ease, fadeOut 0.5s ease 4s forwards;
         font-size: 13px; max-width: 420px;">
        {message}
    </div>
    <style>
        @keyframes slideIn {{ from {{ transform: translateX(100%); opacity: 0; }} to {{ transform: translateX(0); opacity: 1; }} }}
        @keyframes fadeOut {{ from {{ opacity: 1; }} to {{ opacity: 0; }} }}
    </style>
    """, unsafe_allow_html=True)


def render_deductions():
    st.markdown("""<style>
        [data-testid="stSidebarNav"] { display: none !important; }
        header[data-testid="stHeader"] { display: none !important; }
    </style>""", unsafe_allow_html=True)

    if not st.session_state.get("logged_in"):
        st.warning("Please sign in from the main page.")
        st.page_link("app.py", label="← Go to Login")
        return

    from shared_sidebar import render_sidebar, render_back_home_buttons
    render_sidebar()
    render_back_home_buttons()

    data_service = st.session_state.get("data_service")
    if not data_service:
        st.error("Data service not initialized.")
        return

    _apply_page_styles()

    persona = st.session_state.get("persona", ANALYST)
    analyst_id = st.session_state.get("analyst_id")
    user_name = st.session_state.get("user_name", "User")
    analyst_filter = analyst_id if persona == ANALYST else None

    # Show toast if pending
    if st.session_state.get("ded_toast"):
        _show_toast(st.session_state.ded_toast, st.session_state.get("ded_toast_type", "success"))
        st.session_state.ded_toast = None
        st.session_state.ded_toast_type = None

    st.markdown("### 📄 Deductions")
    st.caption(f"Viewing as: **{user_name}** ({persona})")

    deductions = data_service.get_deductions(analyst_filter=analyst_filter)

    if deductions.empty:
        st.info("No deductions found.")
        return

    # Summary KPIs
    open_ded = deductions[~deductions["status"].isin(["Approved", "Denied", "Written Off"])]
    total_amount = open_ded["amount"].sum()
    total_count = len(open_ded)
    unique_customers = open_ded["customer_name"].nunique()
    critical_count = len(open_ded[open_ded["days_open"] > 90])
    deadline_count = len(open_ded[open_ded["days_to_deadline"] <= 7])
    invalid_count = len(open_ded[~open_ded["predicted_valid"]])

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1: st.metric("👥 Customers", unique_customers)
    with c2: st.metric("📄 Open", total_count)
    with c3: st.metric("💰 Amount", f"₹{total_amount:,.0f}")
    with c4: st.metric("🔴 Critical", critical_count)
    with c5: st.metric("⚠️ Deadline ≤7d", deadline_count)
    with c6: st.metric("❌ Invalid", invalid_count)

    st.divider()

    # Filters
    st.markdown("**Filters**")
    cf1, cf2, cf3, cf4, cf5 = st.columns(5)
    with cf1:
        customer_names = ["All"] + sorted(deductions["customer_name"].unique().tolist())
        sel_customer = st.selectbox("Customer", customer_names)
    with cf2:
        aging_opts = ["All", "0-30 days", "31-60 days", "61-90 days", ">90 days"]
        sel_aging = st.selectbox("Aging Bucket", aging_opts)
    with cf3:
        cat_opts = ["All", "Trade", "Non-Trade"]
        sel_category = st.selectbox("Category", cat_opts)
    with cf4:
        status_opts = ["All"] + sorted(deductions["status"].dropna().unique().tolist())
        sel_status = st.selectbox("Status", status_opts)
    with cf5:
        validity_opts = ["All", "Predicted Valid", "Predicted Invalid"]
        sel_validity = st.selectbox("Validity", validity_opts)

    filtered = open_ded.copy()
    if sel_customer != "All":
        filtered = filtered[filtered["customer_name"] == sel_customer]
    if sel_aging != "All":
        if sel_aging == "0-30 days": filtered = filtered[filtered["days_open"] <= 30]
        elif sel_aging == "31-60 days": filtered = filtered[(filtered["days_open"] > 30) & (filtered["days_open"] <= 60)]
        elif sel_aging == "61-90 days": filtered = filtered[(filtered["days_open"] > 60) & (filtered["days_open"] <= 90)]
        elif sel_aging == ">90 days": filtered = filtered[filtered["days_open"] > 90]
    if sel_category != "All":
        filtered = filtered[filtered["category"] == sel_category]
    if sel_status != "All":
        filtered = filtered[filtered["status"] == sel_status]
    if sel_validity == "Predicted Valid":
        filtered = filtered[filtered["predicted_valid"]]
    elif sel_validity == "Predicted Invalid":
        filtered = filtered[~filtered["predicted_valid"]]

    st.markdown(f"**Showing {len(filtered)} deductions across {filtered['customer_name'].nunique()} customers**")
    st.divider()

    if filtered.empty:
        st.info("No deductions match the current filters.")
        return

    # Group by customer
    grouped = filtered.groupby("customer_name").agg(
        total_amount=("amount", "sum"),
        ded_count=("amount", "count"),
        max_days=("days_open", "max"),
        customer_id=("customer_id", "first"),
        min_deadline=("days_to_deadline", "min"),
    ).sort_values("total_amount", ascending=False).reset_index()

    customers = data_service.get_customers(analyst_filter=analyst_filter)

    for _, cust_row in grouped.iterrows():
        cust_name = cust_row["customer_name"]
        total = cust_row["total_amount"]
        count = cust_row["ded_count"]
        max_days = cust_row["max_days"]
        min_dl = cust_row["min_deadline"]
        urgency = _get_urgency_label(max_days)
        dl_warning = f" | ⚠️ Deadline in {min_dl}d" if min_dl <= 15 else ""
        cust_id = cust_row["customer_id"]

        with st.expander(
            f"**{cust_name}** — {count} deduction{'s' if count > 1 else ''} · ₹{total:,.0f} · Max {max_days}d · {urgency}{dl_warning}",
            expanded=False
        ):
            # Customer summary
            cc1, cc2, cc3, cc4 = st.columns(4)
            with cc1: st.metric("Total Amount", f"₹{total:,.0f}")
            with cc2: st.metric("Deductions", int(count))
            with cc3: st.metric("Max Days Open", int(max_days))
            with cc4:
                cust_info = customers[customers["customer_id"] == cust_id]
                if not cust_info.empty:
                    risk = cust_info.iloc[0].get("risk_level", "N/A")
                    risk_colors = {"High": "#E74C3C", "Medium": "#E67E22", "Low": "#2ECC71"}
                    st.markdown("**Risk Level**")
                    st.markdown(f"<span style='color:{risk_colors.get(risk, '#888')}; font-size: 20px; font-weight: 700;'>{risk}</span>", unsafe_allow_html=True)

            if not cust_info.empty:
                ci = cust_info.iloc[0]
                ic1, ic2, ic3 = st.columns(3)
                with ic1: st.caption(f"📧 {ci.get('email', 'N/A')}")
                with ic2: st.caption(f"📞 {ci.get('phone', 'N/A')}")
                with ic3: st.caption(f"🏭 {ci.get('industry', 'N/A')}")

            st.markdown("---")

            # ─── Each deduction with ACTION BUTTONS ───
            cust_deds = filtered[filtered["customer_name"] == cust_name].sort_values("days_open", ascending=False)

            for _, ded in cust_deds.iterrows():
                ded_id = ded["deduction_id"]
                days = ded["days_open"]
                valid_icon = "✅ Valid" if ded["predicted_valid"] else "❌ Invalid"
                valid_color = "#2ECC71" if ded["predicted_valid"] else "#E74C3C"
                dl_icon = "🔴" if ded["days_to_deadline"] <= 7 else "🟠" if ded["days_to_deadline"] <= 15 else ""

                # Backup doc status
                docs = []
                docs.append(f"{'✅' if ded['has_claim_copy'] else '❌'} Claim")
                if ded["deduction_type"] in ("shortage", "damage"):
                    docs.append(f"{'✅' if ded['has_pod'] else '❌'} POD")
                docs.append(f"{'✅' if ded['has_invoice_copy'] else '❌'} Invoice")
                if ded["category"] == "Trade":
                    docs.append(f"{'✅' if ded['has_promo_agreement'] else '❌'} Promo Agmt")
                docs_str = " &nbsp;|&nbsp; ".join(docs)

                # Deduction card
                # Build evidence summary for the card
                evidence = ded.get("validity_evidence", {})
                if isinstance(evidence, str):
                    import json as _json
                    try:
                        evidence = _json.loads(evidence)
                    except Exception:
                        evidence = {}

                evidence_lines = ""
                if evidence:
                    for factor, finding in evidence.items():
                        # Color code: green if it supports valid, red if supports invalid
                        if any(kw in finding.lower() for kw in ["confirms", "found in tpm", "matches", "within", "trustworthy", "justified", "supported", "legitimate", "plausible", "merit"]):
                            ev_color = "#2ECC71"
                            ev_icon = "✅"
                        else:
                            ev_color = "#E74C3C"
                            ev_icon = "⚠️"
                        factor_label = factor.replace("_", " ").title()
                        evidence_lines += f'<div style="font-size: 12px; color: {ev_color}; margin: 2px 0; padding-left: 12px;">{ev_icon} <b>{factor_label}:</b> {finding}</div>'

                validity_label = "VALID" if ded["predicted_valid"] else "INVALID"

                st.markdown(f"""
                <div class="ded-sub-card {_get_urgency_class(days)}">
                    <div style="font-size: 16px; font-weight: 600; color: #f0e6ff;">
                        {ded_id} — {ded['deduction_label']}
                        <span style="float: right; color: {valid_color}; font-size: 14px; font-weight: 700;">
                            AI: {validity_label} ({ded['validity_score']:.0%})
                        </span>
                    </div>
                    <div style="font-size: 14px; color: #b8a9d4; margin-top: 5px;">
                        💰 ₹{ded['amount']:,.0f} · 📅 {days}d open · ⏰ {ded['days_to_deadline']}d to deadline {dl_icon} · {ded['category']} · Status: {ded['status']}
                    </div>
                    <div style="font-size: 13px; color: #9585b0; margin-top: 4px;">
                        Reason: {ded['customer_reason']} · Code: {ded['reason_code']} · Invoice: {ded['related_invoice']}
                    </div>
                    <div style="font-size: 13px; color: #b8a9d4; margin-top: 6px;">
                        📎 Docs: {docs_str}
                    </div>
                    <div style="margin-top: 8px; padding: 8px 10px; background: rgba(255,255,255,0.03); border-radius: 6px; border: 1px solid rgba(255,255,255,0.06);">
                        <div style="font-size: 12px; color: #FFE600; font-weight: 600; margin-bottom: 4px; text-transform: uppercase; letter-spacing: 0.5px;">AI Evidence ({ded['validity_score']:.0%} {validity_label})</div>
                        {evidence_lines if evidence_lines else '<div style="font-size: 12px; color: #9585b0;">No evidence breakdown available</div>'}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # ──── ACTION BUTTONS ────
                safe_key = f"{ded_id}_{cust_name}".replace(" ", "_").replace("-", "_")
                action_col1, action_col2, action_col3, action_col4 = st.columns(4)

                with action_col1:
                    # DENY — send denial correspondence
                    if not ded["predicted_valid"]:
                        if st.button("📧 Send Denial", key=f"deny_{safe_key}", use_container_width=True):
                            st.session_state[f"confirm_deny_{safe_key}"] = True

                with action_col2:
                    # APPROVE — mark as valid
                    if ded["predicted_valid"]:
                        if st.button("✅ Approve Valid", key=f"approve_{safe_key}", use_container_width=True):
                            st.session_state[f"confirm_approve_{safe_key}"] = True

                with action_col3:
                    # WRITE-OFF — for low value items
                    if ded["amount"] < WRITEOFF_ANALYST_THRESHOLD:
                        if st.button("💸 Write Off", key=f"wo_{safe_key}", use_container_width=True):
                            st.session_state[f"confirm_wo_{safe_key}"] = True

                with action_col4:
                    # RESEARCH NOTE
                    if st.button("📝 Add Note", key=f"note_{safe_key}", use_container_width=True):
                        st.session_state[f"show_note_{safe_key}"] = True

                # ──── CONFIRMATION DIALOGS ────

                # Deny confirmation
                if st.session_state.get(f"confirm_deny_{safe_key}"):
                    st.warning(f"**Send denial to {cust_name}** for {ded_id} (₹{ded['amount']:,.0f})?")
                    st.caption(f"Type: {ded['deduction_label']} | Reason: {ded['customer_reason']} | Attached docs: {', '.join(d.split(' ',1)[1] for d in docs if d.startswith('✅'))}")
                    dc1, dc2 = st.columns(2)
                    with dc1:
                        if st.button("Confirm Send", key=f"confirm_deny_yes_{safe_key}", type="primary"):
                            # Send the email
                            from actions.email_sender import send_denial_email
                            cust_email = ci.get("email", "faaalguniii10@gmail.com") if not cust_info.empty else "faaalguniii10@gmail.com"
                            result = send_denial_email(
                                customer_email=cust_email,
                                customer_name=cust_name,
                                deduction_id=ded_id,
                                amount=ded["amount"],
                                deduction_type=ded["deduction_label"],
                                days_open=days,
                                reason_code=ded["reason_code"],
                                supporting_docs={
                                    "pod": ded.get("has_pod", False),
                                    "invoice": ded.get("has_invoice_copy", False),
                                },
                            )
                            # Log it
                            _log_action(
                                "denial", ded_id, cust_name, ded["amount"],
                                detail=f"Denial sent to {cust_email} | {ded['deduction_label']} | {result.get('status', 'sent')}",
                                deduction_type=ded["deduction_label"],
                                email=cust_email,
                                result=result.get("status", "sent"),
                            )
                            st.session_state[f"confirm_deny_{safe_key}"] = False
                            st.session_state.ded_toast = f"Denial correspondence sent to {cust_name} for {ded_id}"
                            st.session_state.ded_toast_type = "success"
                            st.rerun()
                    with dc2:
                        if st.button("Cancel", key=f"confirm_deny_no_{safe_key}"):
                            st.session_state[f"confirm_deny_{safe_key}"] = False
                            st.rerun()

                # Approve confirmation
                if st.session_state.get(f"confirm_approve_{safe_key}"):
                    st.info(f"**Approve {ded_id}** as valid deduction? This will issue a credit memo for ₹{ded['amount']:,.0f} to {cust_name}.")
                    ac1, ac2 = st.columns(2)
                    with ac1:
                        if st.button("Confirm Approve", key=f"confirm_approve_yes_{safe_key}", type="primary"):
                            _log_action(
                                "approval", ded_id, cust_name, ded["amount"],
                                detail=f"Approved as valid | {ded['deduction_label']} | Credit memo issued",
                                deduction_type=ded["deduction_label"],
                            )
                            st.session_state[f"confirm_approve_{safe_key}"] = False
                            st.session_state.ded_toast = f"Deduction {ded_id} approved — credit memo issued to {cust_name}"
                            st.session_state.ded_toast_type = "info"
                            st.rerun()
                    with ac2:
                        if st.button("Cancel", key=f"confirm_approve_no_{safe_key}"):
                            st.session_state[f"confirm_approve_{safe_key}"] = False
                            st.rerun()

                # Write-off confirmation
                if st.session_state.get(f"confirm_wo_{safe_key}"):
                    st.warning(f"**Write off {ded_id}** (₹{ded['amount']:,.0f})? Enter a reason:")
                    wo_reason = st.text_input("Reason for write-off", key=f"wo_reason_{safe_key}",
                                              placeholder="e.g., Below threshold — research cost exceeds recovery value")
                    wc1, wc2 = st.columns(2)
                    with wc1:
                        if st.button("Submit Write-off", key=f"confirm_wo_yes_{safe_key}", type="primary"):
                            if not wo_reason:
                                st.error("Reason is required for write-off.")
                            else:
                                from persistence import add_writeoff_request
                                add_writeoff_request(
                                    analyst_name=user_name,
                                    analyst_id=analyst_id,
                                    deduction_id=ded_id,
                                    customer_name=cust_name,
                                    amount=ded["amount"],
                                    reason=wo_reason,
                                    days_open=days,
                                )
                                _log_action(
                                    "writeoff", ded_id, cust_name, ded["amount"],
                                    detail=f"Write-off requested | Reason: {wo_reason}",
                                    reason=wo_reason,
                                    status="pending",
                                )
                                st.session_state[f"confirm_wo_{safe_key}"] = False
                                st.session_state.ded_toast = f"Write-off request submitted for {ded_id} (₹{ded['amount']:,.0f})"
                                st.session_state.ded_toast_type = "warning"
                                st.rerun()
                    with wc2:
                        if st.button("Cancel", key=f"confirm_wo_no_{safe_key}"):
                            st.session_state[f"confirm_wo_{safe_key}"] = False
                            st.rerun()

                # Research note
                if st.session_state.get(f"show_note_{safe_key}"):
                    note_text = st.text_area("Research note", key=f"note_text_{safe_key}",
                                             placeholder="e.g., Gathered POD from FedEx portal — delivery confirmed, claim is invalid")
                    nc1, nc2 = st.columns(2)
                    with nc1:
                        if st.button("Save Note", key=f"save_note_{safe_key}", type="primary"):
                            if note_text:
                                _log_action(
                                    "research", ded_id, cust_name, ded["amount"],
                                    detail=f"Research note: {note_text}",
                                    note=note_text,
                                )
                                st.session_state[f"show_note_{safe_key}"] = False
                                st.session_state.ded_toast = f"Research note saved for {ded_id}"
                                st.session_state.ded_toast_type = "success"
                                st.rerun()
                            else:
                                st.error("Please enter a note.")
                    with nc2:
                        if st.button("Cancel", key=f"cancel_note_{safe_key}"):
                            st.session_state[f"show_note_{safe_key}"] = False
                            st.rerun()

                st.markdown("")  # spacing between deductions


render_deductions()
