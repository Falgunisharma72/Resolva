"""Deduction-specific charts — type distribution, validity, trade vs non-trade."""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from config import EY_YELLOW, EY_DARK

def _title_color():
    return "#e6edf3" if st.session_state.get("dark_mode", True) else EY_DARK


def type_distribution_chart(deductions_df):
    """Donut chart showing deduction amount by type."""
    type_summary = deductions_df.groupby("deduction_label")["amount"].sum().sort_values(ascending=False).reset_index()

    fig = px.pie(
        type_summary, names="deduction_label", values="amount",
        hole=0.5,
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    fig.update_traces(
        textinfo="percent", textposition="inside", textfont_size=10,
        hovertemplate="<b>%{label}</b><br>Amount: ₹%{value:,.0f}<br>Share: %{percent}<extra></extra>",
    )
    fig.update_layout(
        title=dict(text="Deductions by Type", font=dict(size=14, color=_title_color())),
        height=400,
        margin=dict(t=50, b=50, l=10, r=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.02, font=dict(size=10)),
    )
    return fig


def trade_vs_nontrade_chart(deductions_df):
    """Bar chart comparing trade vs non-trade deductions."""
    cat_summary = deductions_df.groupby("category").agg(
        total_amount=("amount", "sum"),
        count=("deduction_id", "count"),
    ).reset_index()

    colors = {"Trade": EY_YELLOW, "Non-Trade": "#EE5A24"}

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=cat_summary["category"],
        y=cat_summary["total_amount"],
        marker_color=[colors.get(c, "#888") for c in cat_summary["category"]],
        text=[f"₹{v:,.0f}" for v in cat_summary["total_amount"]],
        textposition="outside",
        hovertemplate="<b>%{x}</b><br>Amount: ₹%{y:,.0f}<extra></extra>",
    ))

    fig.update_layout(
        title=dict(text="Trade vs Non-Trade Deductions", font=dict(size=14, color=_title_color())),
        height=380,
        margin=dict(t=50, b=40, l=50, r=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(gridcolor="rgba(128,128,128,0.15)"),
        yaxis=dict(title="Amount (₹)", gridcolor="rgba(128,128,128,0.15)"),
        showlegend=False,
    )
    return fig


def validity_prediction_chart(deductions_df):
    """Gauge-style chart showing predicted valid vs invalid split."""
    valid_count = len(deductions_df[deductions_df["predicted_valid"]])
    invalid_count = len(deductions_df[~deductions_df["predicted_valid"]])
    valid_amount = deductions_df[deductions_df["predicted_valid"]]["amount"].sum()
    invalid_amount = deductions_df[~deductions_df["predicted_valid"]]["amount"].sum()

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=["By Count", "By Amount (₹)"],
        y=[valid_count, valid_amount],
        name="Predicted Valid",
        marker_color="#2ECC71",
        text=[f"{valid_count}", f"₹{valid_amount:,.0f}"],
        textposition="inside",
    ))
    fig.add_trace(go.Bar(
        x=["By Count", "By Amount (₹)"],
        y=[invalid_count, invalid_amount],
        name="Predicted Invalid",
        marker_color="#EE5A24",
        text=[f"{invalid_count}", f"₹{invalid_amount:,.0f}"],
        textposition="inside",
    ))

    fig.update_layout(
        barmode="stack",
        title=dict(text="AI Validity Predictions", font=dict(size=14, color=_title_color())),
        height=380,
        margin=dict(t=50, b=40, l=50, r=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", yanchor="top", y=-0.1, xanchor="center", x=0.5, font=dict(size=10)),
        yaxis=dict(gridcolor="rgba(128,128,128,0.15)"),
    )
    return fig


def win_rate_chart(win_rate_df):
    """Horizontal bar chart showing win rate by deduction type."""
    from data.mock_data import DEDUCTION_TYPES
    win_rate_df = win_rate_df.copy()
    win_rate_df["label"] = win_rate_df["deduction_type"].map(
        lambda x: DEDUCTION_TYPES.get(x, {}).get("label", x)
    )

    fig = px.bar(
        win_rate_df.sort_values("win_rate"),
        y="label", x="win_rate", orientation="h",
        color="win_rate",
        color_continuous_scale=["#EE5A24", "#FFE600", "#2ECC71"],
        text=[f"{v}%" for v in win_rate_df.sort_values("win_rate")["win_rate"]],
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(
        title=dict(text="Win Rate by Deduction Type", font=dict(size=14, color=_title_color())),
        height=420,
        margin=dict(t=50, b=40, l=160, r=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(title="Win Rate (%)", gridcolor="rgba(128,128,128,0.15)", range=[0, 100]),
        yaxis=dict(title=""),
        coloraxis_showscale=False,
    )
    return fig
