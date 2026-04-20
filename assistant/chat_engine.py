"""Chat engine for the Dispute Management AI assistant.
Keyword-based response engine for Deductions Analyst and Manager."""

import json
import re
from datetime import datetime, timedelta
from config import ANALYST, MANAGER
from assistant.prompts import ANALYST_SYSTEM_PROMPT, MANAGER_SYSTEM_PROMPT


def _extract_number(text):
    text = text.replace("₹", "").replace("rs.", "").replace("rs", "").replace("inr", "")
    lakh = re.search(r'([\d.]+)\s*lakh', text, re.IGNORECASE)
    if lakh:
        return float(lakh.group(1)) * 100000
    crore = re.search(r'([\d.]+)\s*crore', text, re.IGNORECASE)
    if crore:
        return float(crore.group(1)) * 10000000
    match = re.search(r'[\d,]+\.?\d*', text)
    if match:
        return float(match.group().replace(",", ""))
    return None


def _extract_customer_name(query, data_service, analyst_filter=None):
    deductions = data_service.get_deductions(analyst_filter=analyst_filter)
    customer_names = deductions["customer_name"].unique()
    query_lower = query.lower()
    for name in customer_names:
        if name.lower() in query_lower:
            return name
    for name in customer_names:
        words = name.lower().split()
        for word in words:
            if len(word) > 3 and word in query_lower:
                return name
    return None


def _suggest_action_for_remark(remark_text, data_service, analyst_filter):
    r = remark_text.lower()
    deductions = data_service.get_deductions(analyst_filter=analyst_filter)
    customer_names = deductions["customer_name"].unique() if not deductions.empty else []
    mentioned_customer = None
    for name in customer_names:
        if name.lower() in r or any(w in r for w in name.lower().split() if len(w) > 3):
            mentioned_customer = name
            break

    if mentioned_customer:
        cust_ded = deductions[deductions["customer_name"] == mentioned_customer]
        total = cust_ded["amount"].sum()
        max_days = cust_ded["days_open"].max()
        return f"You have {len(cust_ded)} deduction(s) for {mentioned_customer} totaling ₹{total:,.0f} (max {max_days}d open). Ask me \"show deductions for {mentioned_customer}\" to review."

    if any(kw in r for kw in ["deadline", "expir", "urgent"]):
        return "Ask me \"which deductions are nearing deadline?\" to see urgent items."
    if any(kw in r for kw in ["backup", "document", "pod", "claim"]):
        return "Ask me \"show missing backup documents\" to see what needs to be gathered."
    if any(kw in r for kw in ["deny", "denial", "dispute", "correspondence"]):
        return "Ask me \"draft denial for [deduction ID]\" to prepare correspondence."
    if any(kw in r for kw in ["write-off", "writeoff", "write off"]):
        return "Ask me \"which deductions should be written off?\" to review low-value items."
    if any(kw in r for kw in ["priorit", "focus", "urgent", "critical"]):
        return "Ask me \"which deductions should I prioritize today?\" to get your action list."
    if any(kw in r for kw in ["win rate", "recovery"]):
        return "Ask me \"what is the win rate by type?\" for recovery analysis."

    return "Review this remark and take the suggested action. Ask me for help with any specific follow-up."


def _generate_insights(data_service, analyst_filter, persona, deductions=None):
    """Generate reasoning and recommendations based on data patterns."""
    if deductions is None:
        deductions = data_service.get_deductions(analyst_filter=analyst_filter)
    open_ded = deductions[~deductions["status"].isin(["Approved", "Denied", "Written Off"])]
    if open_ded.empty:
        return ""

    lines = []
    total_open = open_ded["amount"].sum()
    critical = open_ded[open_ded["days_open"] > 90]
    nearing_deadline = open_ded[open_ded["days_to_deadline"] <= 7]
    predicted_invalid = open_ded[~open_ded["predicted_valid"]]

    lines.append("\n---\n**💡 Key Insights:**\n")

    # Deadline urgency
    if len(nearing_deadline) > 0:
        dl_amount = nearing_deadline["amount"].sum()
        lines.append(f"- **⚠️ DEADLINE ALERT:** {len(nearing_deadline)} deduction(s) worth ₹{dl_amount:,.0f} expire within 7 days — act immediately or lose right to dispute.")

    # Recovery opportunity
    if len(predicted_invalid) > 0:
        inv_amount = predicted_invalid["amount"].sum()
        pct = round(inv_amount / max(total_open, 1) * 100, 1)
        lines.append(f"- **Recovery opportunity:** {len(predicted_invalid)} deductions predicted invalid (₹{inv_amount:,.0f}, {pct}% of open value) — these are worth investigating first.")

    # Customer concentration
    cust_totals = open_ded.groupby("customer_name")["amount"].sum().sort_values(ascending=False)
    if len(cust_totals) > 0:
        top1_pct = round(cust_totals.iloc[0] / max(total_open, 1) * 100, 1)
        if top1_pct > 25:
            lines.append(f"- **Customer concentration:** {cust_totals.index[0]} drives {top1_pct}% of open deductions — consider a strategic conversation with their procurement team.")

    # Missing backup
    missing_claim = len(open_ded[~open_ded["has_claim_copy"]])
    if missing_claim > 5:
        lines.append(f"- **Document gap:** {missing_claim} deductions are missing claim copies — these cannot be properly researched until backup is aggregated.")

    # Aging drift
    if len(critical) > 0:
        critical_pct = round(critical["amount"].sum() / max(total_open, 1) * 100, 1)
        lines.append(f"- **Aging drift:** {len(critical)} deductions (₹{critical['amount'].sum():,.0f}, {critical_pct}%) have crossed 90 days — recovery probability drops significantly past this point.")

    lines.append("\n**🎯 Recommended Next Steps:**\n")

    step = 1
    if len(nearing_deadline) > 0:
        lines.append(f"{step}. **Resolve deadline items TODAY** — {len(nearing_deadline)} deductions expire within 7 days.")
        step += 1
    if len(predicted_invalid) > 5:
        lines.append(f"{step}. **Focus on predicted invalid deductions** — gather backup documents and send denial correspondence for the top 5 by value.")
        step += 1
    if missing_claim > 3:
        lines.append(f"{step}. **Aggregate missing backup** — {missing_claim} deductions need claim copies from customer portals.")
        step += 1
    if persona == ANALYST:
        lines.append(f"{step}. **Quick wins:** Write off deductions under ₹5,000 where research cost exceeds recovery value.")
    else:
        lines.append(f"{step}. **Review team workload** — ensure deadline items are evenly distributed and not bottlenecked.")

    return "\n".join(lines)


def _build_response(query, data_service, persona, analyst_id=None):
    """Build response for any dispute management question."""
    q = query.lower().strip()
    analyst_filter = analyst_id if persona == ANALYST else None

    # ═══════ DDO — Days Deduction Outstanding ═══════
    if any(kw in q for kw in ["ddo", "days deduction outstanding", "days outstanding",
                               "average resolution time", "resolution speed"]):
        deductions = data_service.get_deductions(analyst_filter=analyst_filter)
        open_ded = deductions[~deductions["status"].isin(["Approved", "Denied", "Written Off"])]
        if open_ded.empty:
            return "No open deductions to calculate DDO."

        total = open_ded["amount"].sum()
        weighted_ddo = (open_ded["amount"] * open_ded["days_open"]).sum() / total if total > 0 else 0
        avg_days = open_ded["days_open"].mean()

        lines = ["**📊 Days Deduction Outstanding (DDO) Analysis:**\n"]
        lines.append(f"- **Weighted DDO:** {weighted_ddo:.1f} days")
        lines.append(f"- **Average Days Open:** {avg_days:.1f} days")
        lines.append(f"- **Total Open Deductions:** ₹{total:,.0f}")
        lines.append(f"- **Open Count:** {len(open_ded)}")

        if weighted_ddo > 90:
            lines.append(f"\n🔴 **DDO is critically high.** Many deductions are aging past recovery windows.")
        elif weighted_ddo > 60:
            lines.append(f"\n🟠 **DDO is elevated.** Focus on resolving 60+ day items before they become unrecoverable.")
        elif weighted_ddo > 30:
            lines.append(f"\n🟡 **DDO is moderate.** Continue regular processing.")
        else:
            lines.append(f"\n🟢 **DDO is healthy.** Good resolution pace.")
        lines.append(_generate_insights(data_service, analyst_filter, persona, deductions))
        return "\n".join(lines)

    # ═══════ Win Rate / Recovery Rate ═══════
    if any(kw in q for kw in ["win rate", "recovery rate", "net recovery", "nrr",
                               "how effective", "dispute success"]):
        win_df = data_service.get_win_rate_by_type()
        history = data_service.get_resolution_history(analyst_filter=analyst_filter)
        total_recovered = history["recovered_amount"].sum()
        total_amount = history["amount"].sum()
        overall_nrr = round(total_recovered / max(total_amount, 1) * 100, 1)
        wins = len(history[history["outcome"].isin(["recovered", "partial_recovery"])])
        overall_win = round(wins / max(len(history), 1) * 100, 1)

        lines = ["**📊 Win Rate & Net Recovery Analysis:**\n"]
        lines.append(f"- **Overall Win Rate:** {overall_win}%")
        lines.append(f"- **Net Recovery Rate (NRR):** {overall_nrr}%")
        lines.append(f"- **Total Recovered:** ₹{total_recovered:,.0f}")
        lines.append(f"- **Total Disputed:** ₹{total_amount:,.0f}")
        lines.append(f"\n**Win Rate by Deduction Type:**\n")
        lines.append("| Type | Cases | Win Rate | Recovery Rate | Avg Days |")
        lines.append("|------|-------|----------|---------------|----------|")
        for _, row in win_df.iterrows():
            lines.append(f"| {row['deduction_type']} | {row['total_cases']} | {row['win_rate']}% | {row['recovery_rate']}% | {row['avg_days_to_resolve']:.0f} |")
        return "\n".join(lines)

    # ═══════ Priority / What to work on ═══════
    if any(kw in q for kw in ["priorit", "which should i", "what to work on",
                               "focus today", "top deductions", "action list"]):
        priority_df = data_service.get_priority_deductions(analyst_filter=analyst_filter, top_n=10)
        if priority_df.empty:
            return "No open deductions to prioritize."

        lines = ["**📋 Priority Deductions for Today:**\n"]
        lines.append("| # | Deduction ID | Customer | Type | Amount | Days | Deadline | Valid? | Priority |")
        lines.append("|---|-------------|----------|------|--------|------|----------|--------|----------|")
        for i, (_, row) in enumerate(priority_df.iterrows(), 1):
            valid_icon = "✅" if row.get("predicted_valid", False) else "❌"
            deadline_warning = "⚠️" if row.get("days_to_deadline", 999) <= 7 else ""
            lines.append(
                f"| {i} | {row['deduction_id']} | {row['customer_name'][:20]} | {row.get('deduction_label', '')} | "
                f"₹{row['amount']:,.0f} | {row['days_open']}d | {row.get('days_to_deadline', 'N/A')}d {deadline_warning} | "
                f"{valid_icon} | {row['priority']} |"
            )
        lines.append(_generate_insights(data_service, analyst_filter, persona))
        return "\n".join(lines)

    # ═══════ Deadline alerts ═══════
    if any(kw in q for kw in ["deadline", "expiring", "nearing deadline", "about to expire"]):
        deductions = data_service.get_deductions(analyst_filter=analyst_filter)
        open_ded = deductions[~deductions["status"].isin(["Approved", "Denied", "Written Off"])]
        urgent = open_ded[open_ded["days_to_deadline"] <= 15].sort_values("days_to_deadline")

        if urgent.empty:
            return "No deductions are nearing their dispute deadline. All clear."

        lines = [f"**⏰ Deductions Nearing Deadline ({len(urgent)} items):**\n"]
        lines.append("| Deduction ID | Customer | Amount | Days to Deadline | Status |")
        lines.append("|-------------|----------|--------|-----------------|--------|")
        for _, row in urgent.iterrows():
            icon = "🔴" if row["days_to_deadline"] <= 7 else "🟠"
            lines.append(
                f"| {row['deduction_id']} | {row['customer_name'][:25]} | ₹{row['amount']:,.0f} | "
                f"{icon} {row['days_to_deadline']}d | {row['status']} |"
            )
        return "\n".join(lines)

    # ═══════ Backup document status ═══════
    if any(kw in q for kw in ["backup", "document", "missing document", "claim copy",
                               "pod", "proof of delivery"]):
        status = data_service.get_backup_status_summary(analyst_filter=analyst_filter)
        lines = ["**📎 Backup Document Status:**\n"]
        lines.append(f"- **Total Open Deductions:** {status['total_open']}")
        lines.append(f"- **Missing Claim Copies:** {status['missing_claim_copy']} ❌")
        lines.append(f"- **Missing PODs (for shortage/damage):** {status['missing_pod']} ❌")
        lines.append(f"- **Missing Invoice Copies:** {status['missing_invoice']} ❌")
        lines.append(f"- **Missing Promo Agreements (for trade):** {status['missing_promo_agreement']} ❌")
        lines.append(f"\n💡 **Tip:** Gather missing claim copies first — they are required for all deduction research. Use customer portals or request via email.")
        return "\n".join(lines)

    # ═══════ Trade vs Non-Trade ═══════
    if any(kw in q for kw in ["trade vs", "trade and non", "non-trade", "nontrade",
                               "category breakdown", "trade split"]):
        deductions = data_service.get_deductions(analyst_filter=analyst_filter)
        open_ded = deductions[~deductions["status"].isin(["Approved", "Denied", "Written Off"])]
        trade = open_ded[open_ded["category"] == "Trade"]
        nontrade = open_ded[open_ded["category"] == "Non-Trade"]

        lines = ["**📊 Trade vs Non-Trade Deductions:**\n"]
        lines.append(f"| Category | Count | Amount | Avg Days Open |")
        lines.append(f"|----------|-------|--------|---------------|")
        lines.append(f"| Trade | {len(trade)} | ₹{trade['amount'].sum():,.0f} | {trade['days_open'].mean():.0f} |")
        lines.append(f"| Non-Trade | {len(nontrade)} | ₹{nontrade['amount'].sum():,.0f} | {nontrade['days_open'].mean():.0f} |")

        lines.append(f"\n**By Type:**\n")
        type_summary = open_ded.groupby("deduction_label").agg(
            count=("deduction_id", "count"), total=("amount", "sum")
        ).sort_values("total", ascending=False).reset_index()
        lines.append("| Type | Count | Amount |")
        lines.append("|------|-------|--------|")
        for _, row in type_summary.iterrows():
            lines.append(f"| {row['deduction_label']} | {row['count']} | ₹{row['total']:,.0f} |")
        return "\n".join(lines)

    # ═══════ Summary / Overview ═══════
    if any(kw in q for kw in ["summary", "overview", "total", "how much", "status",
                               "open deduction", "dashboard"]):
        summary = data_service.get_overdue_summary(analyst_filter=analyst_filter)
        scope = "your portfolio" if persona == ANALYST else "all customers"
        lines = [f"**📊 Deductions Summary ({scope}):**\n"]
        lines.append(f"- **Total Open Amount:** ₹{summary['total_open_amount']:,.0f}")
        lines.append(f"- **Open Deductions:** {summary['total_open_deductions']}")
        lines.append(f"- 🔴 Critical (>90d): {summary['critical_count']}")
        lines.append(f"- 🟠 High (61-90d): {summary['high_count']}")
        lines.append(f"- 🟡 Medium (31-60d): {summary['medium_count']}")
        lines.append(f"- 🟢 Low (0-30d): {summary['low_count']}")
        lines.append(f"- **Trade:** ₹{summary['trade_amount']:,.0f}")
        lines.append(f"- **Non-Trade:** ₹{summary['nontrade_amount']:,.0f}")
        lines.append(f"- **Predicted Invalid:** {summary['predicted_invalid_count']} (recovery targets)")
        lines.append(f"- **⚠️ Nearing Deadline (≤7d):** {summary['nearing_deadline']}")
        lines.append(f"- **Missing Backup:** {summary['missing_backup_count']}")
        lines.append(_generate_insights(data_service, analyst_filter, persona))
        return "\n".join(lines)

    # ═══════ Write-off recommendations ═══════
    if any(kw in q for kw in ["write-off", "writeoff", "write off", "should write off",
                               "low value", "not worth"]):
        deductions = data_service.get_deductions(analyst_filter=analyst_filter)
        open_ded = deductions[~deductions["status"].isin(["Approved", "Denied", "Written Off"])]
        writeoff_candidates = open_ded[
            (open_ded["amount"] < 5000) |
            ((open_ded["amount"] < 15000) & (open_ded["days_open"] > 90) & (open_ded["predicted_valid"]))
        ].sort_values("amount")

        if writeoff_candidates.empty:
            return "No deductions currently meet write-off criteria. All open items are worth pursuing."

        total_wo = writeoff_candidates["amount"].sum()
        lines = [f"**💸 Write-Off Candidates ({len(writeoff_candidates)} items, ₹{total_wo:,.0f} total):**\n"]
        lines.append("| Deduction ID | Customer | Amount | Days Open | Reason |")
        lines.append("|-------------|----------|--------|-----------|--------|")
        for _, row in writeoff_candidates.head(15).iterrows():
            reason = "Below ₹5K threshold" if row["amount"] < 5000 else "Aged + predicted valid"
            lines.append(f"| {row['deduction_id']} | {row['customer_name'][:20]} | ₹{row['amount']:,.0f} | {row['days_open']}d | {reason} |")
        lines.append(f"\n💡 Writing off these items frees analyst time for higher-value recovery work.")
        return "\n".join(lines)

    # ═══════ Customer-specific query ═══════
    customer_name = _extract_customer_name(query, data_service, analyst_filter)
    if customer_name:
        deductions = data_service.get_deductions(analyst_filter=analyst_filter)
        cust_ded = deductions[deductions["customer_name"] == customer_name]
        if cust_ded.empty:
            return f"No deductions found for {customer_name}."

        open_ded = cust_ded[~cust_ded["status"].isin(["Approved", "Denied", "Written Off"])]
        total = open_ded["amount"].sum()
        lines = [f"**📋 Deductions for {customer_name}:**\n"]
        lines.append(f"- **Open Deductions:** {len(open_ded)} (₹{total:,.0f})")
        lines.append(f"- **Total All-time:** {len(cust_ded)}")
        if not open_ded.empty:
            lines.append(f"\n| Deduction ID | Type | Amount | Days Open | Status | Valid? |")
            lines.append(f"|-------------|------|--------|-----------|--------|--------|")
            for _, row in open_ded.sort_values("days_open", ascending=False).iterrows():
                valid_icon = "✅" if row["predicted_valid"] else "❌"
                lines.append(
                    f"| {row['deduction_id']} | {row['deduction_label']} | ₹{row['amount']:,.0f} | "
                    f"{row['days_open']}d | {row['status']} | {valid_icon} |"
                )
        return "\n".join(lines)

    # ═══════ Fallback: General help ═══════
    if persona == ANALYST:
        return (
            "I can help you with:\n\n"
            "- **\"What should I prioritize today?\"** — Get your ranked action list\n"
            "- **\"Show deductions nearing deadline\"** — See urgent items\n"
            "- **\"What is the DDO?\"** — Days Deduction Outstanding analysis\n"
            "- **\"Show missing backup documents\"** — Find what needs to be gathered\n"
            "- **\"Show trade vs non-trade breakdown\"** — Category analysis\n"
            "- **\"Which deductions should be written off?\"** — Low-value candidates\n"
            "- **\"Win rate by type\"** — Which deduction types are worth disputing\n"
            "- **\"Show deductions for [customer name]\"** — Customer-specific view\n"
            "- **\"Summary\"** — Full portfolio overview\n\n"
            "Just ask, and I'll pull the data for you!"
        )
    return (
        "I can help you with:\n\n"
        "- **\"Portfolio summary\"** — Total open deductions overview\n"
        "- **\"Show deduction trends\"** — 12-week open balance trend\n"
        "- **\"Win rate by type\"** — Recovery analysis by deduction category\n"
        "- **\"Team performance\"** — Analyst KPIs and workload\n"
        "- **\"Recovery forecast\"** — Predicted recovery for next 6 weeks\n"
        "- **\"Which customers have the most deductions?\"** — Concentration analysis\n"
        "- **\"DDO analysis\"** — Days Deduction Outstanding\n"
        "- **\"Show deadline alerts\"** — Items expiring soon\n\n"
        "How can I help?"
    )


def chat_with_resolva(user_message, conversation_history, persona, data_service, analyst_id=None):
    """Main chat function — builds response and returns it with updated history."""
    response_text = _build_response(user_message, data_service, persona, analyst_id)

    # Simple history tracking
    conversation_history.append({"role": "user", "content": user_message})
    conversation_history.append({"role": "assistant", "content": response_text})

    # Check if response suggests an action
    action_data = None
    response_lower = response_text.lower()
    if "pending_confirmation" in response_lower:
        # Parse action from response
        pass  # Actions handled by tool execution in the UI layer

    return response_text, conversation_history, action_data
