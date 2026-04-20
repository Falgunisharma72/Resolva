"""Dashboard page with deduction-specific charts and manager analytics."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from config import ANALYST, MANAGER, EY_YELLOW, EY_DARK

CHART_LAYOUT = dict(
    font=dict(family="DM Sans, sans-serif", size=13),
    legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.02),
    margin=dict(t=50, b=40, l=50, r=120),
)


def render_dashboard():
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
        st.error("Data service not initialized. Please go to the main page first.")
        return

    persona = st.session_state.get("persona", ANALYST)
    analyst_filter = st.session_state.get("analyst_id") if persona == ANALYST else None
    user_name = st.session_state.get("user_name", "User")

    st.markdown("### 📊 Dispute Management Dashboard")
    st.caption(f"Viewing as: **{user_name}** ({persona})")

    # KPI Cards
    summary = data_service.get_overdue_summary(analyst_filter=analyst_filter)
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

    st.divider()

    # Row 1: Aging & Type Distribution
    from charts.aging_charts import aging_donut_chart, aging_bar_chart
    from charts.deduction_charts import type_distribution_chart, trade_vs_nontrade_chart, validity_prediction_chart

    aging = data_service.get_aging_summary(analyst_filter=analyst_filter)
    deductions = data_service.get_deductions(analyst_filter=analyst_filter)
    open_ded = deductions[~deductions["status"].isin(["Approved", "Denied", "Written Off"])]

    col_left, col_right = st.columns(2)
    with col_left:
        with st.container(border=True):
            st.markdown("**Deduction Aging Distribution** &nbsp; _Amount by aging bucket_")
            fig = aging_donut_chart(aging)
            fig.update_layout(**CHART_LAYOUT)
            st.plotly_chart(fig, use_container_width=True)
    with col_right:
        with st.container(border=True):
            st.markdown("**Deduction Type Breakdown** &nbsp; _Amount by deduction type_")
            fig = type_distribution_chart(open_ded)
            fig.update_layout(**CHART_LAYOUT)
            st.plotly_chart(fig, use_container_width=True)

    # Row 2: Trade vs Non-Trade & Validity Predictions
    col_left2, col_right2 = st.columns(2)
    with col_left2:
        with st.container(border=True):
            st.markdown("**Trade vs Non-Trade** &nbsp; _Category comparison_")
            fig = trade_vs_nontrade_chart(open_ded)
            fig.update_layout(**CHART_LAYOUT)
            st.plotly_chart(fig, use_container_width=True)
    with col_right2:
        with st.container(border=True):
            st.markdown("**AI Validity Predictions** &nbsp; _Predicted valid vs invalid_")
            fig = validity_prediction_chart(open_ded)
            fig.update_layout(**CHART_LAYOUT)
            st.plotly_chart(fig, use_container_width=True)

    # Row 3: Aging by Customer
    with st.container(border=True):
        st.markdown("**Aging by Customer** &nbsp; _Stacked bars by aging bucket per customer_")
        fig = aging_bar_chart(aging)
        fig.update_layout(**CHART_LAYOUT)
        st.plotly_chart(fig, use_container_width=True)

    # Recovery Forecast
    from charts.kpi_charts import recovery_forecast_chart
    forecast = data_service.get_recovery_forecast()
    with st.container(border=True):
        st.markdown("**Recovery Forecast** &nbsp; _Predicted recovery: yellow=expected, green=optimistic, red=conservative_")
        fig = recovery_forecast_chart(forecast)
        fig.update_layout(**CHART_LAYOUT)
        st.plotly_chart(fig, use_container_width=True)

    # Win Rate by Type
    from charts.deduction_charts import win_rate_chart
    win_df = data_service.get_win_rate_by_type()
    with st.container(border=True):
        st.markdown("**Win Rate by Deduction Type** &nbsp; _Historical success rate for each category_")
        fig = win_rate_chart(win_df)
        fig.update_layout(**CHART_LAYOUT)
        st.plotly_chart(fig, use_container_width=True)

    # ─── Manager Only: Team Analytics ───
    if persona == MANAGER:
        st.divider()

        from charts.kpi_charts import deduction_trend_chart, team_performance_chart, workload_distribution_chart

        # Deduction Trend
        trend = data_service.get_deduction_trends()
        with st.container(border=True):
            st.markdown("**Open Deductions Trend (12 Weeks)**")
            fig = deduction_trend_chart(trend)
            fig.update_layout(**CHART_LAYOUT)
            st.plotly_chart(fig, use_container_width=True)

        # Team Performance
        perf = data_service.get_analyst_performance()
        col_perf, col_work = st.columns([2, 1])
        with col_perf:
            with st.container(border=True):
                st.markdown("**Team Performance**")
                fig = team_performance_chart(perf)
                fig.update_layout(**CHART_LAYOUT)
                st.plotly_chart(fig, use_container_width=True)
        with col_work:
            with st.container(border=True):
                st.markdown("**Workload Distribution**")
                fig = workload_distribution_chart(perf)
                fig.update_layout(**CHART_LAYOUT)
                st.plotly_chart(fig, use_container_width=True)

        # Analyst Profiles
        st.divider()
        st.markdown("### 👥 Team — Analyst Profiles")

        all_deductions = data_service.get_deductions()

        for _, analyst in perf.iterrows():
            analyst_id = analyst["analyst"]
            analyst_ded = all_deductions[all_deductions["assigned_analyst"] == analyst_id]

            from config import USERS
            analyst_name = analyst_id
            for uname, udata in USERS.items():
                if udata.get("analyst_id") == analyst_id:
                    analyst_name = udata["name"]
                    break

            total_ded = len(analyst_ded)
            total_amount = analyst_ded["amount"].sum()
            critical = len(analyst_ded[analyst_ded["days_open"] > 90])
            avg_days = analyst_ded["days_open"].mean() if len(analyst_ded) > 0 else 0
            nrr = analyst["net_recovery_rate"]
            win_rate = analyst["win_rate"]
            nearing = len(analyst_ded[analyst_ded["days_to_deadline"] <= 7])

            with st.expander(f"🔍 {analyst_name} ({analyst_id})", expanded=False):
                c1, c2, c3, c4 = st.columns(4)
                with c1:
                    st.metric("📄 Deductions", total_ded)
                with c2:
                    st.metric("💰 Open Amount", f"₹{total_amount:,.0f}")
                with c3:
                    st.metric("📈 Recovery Rate", f"{nrr}%")
                with c4:
                    st.metric("🏆 Win Rate", f"{win_rate}%")

                c5, c6, c7, c8 = st.columns(4)
                with c5:
                    st.metric("🔴 Critical", critical)
                with c6:
                    st.metric("📅 Avg Days Open", f"{avg_days:.0f}")
                with c7:
                    st.metric("⚠️ Nearing Deadline", nearing)
                with c8:
                    st.metric("✅ Resolved/Week", analyst["deductions_resolved_this_week"])


render_dashboard()
