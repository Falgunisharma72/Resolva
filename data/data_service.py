"""Data service — mock data with computed fields for the dispute management app."""

import pandas as pd
from datetime import datetime, timedelta
from config import (
    PRIORITY_SCORES, HIGH_VALUE_UPLIFT, REPEAT_OFFENDER_UPLIFT,
    DEADLINE_PROXIMITY_UPLIFT, INVALID_PREDICTION_UPLIFT
)


class DataService:
    def __init__(self):
        self.source = "mock"
        self._mock = None
        self._load_mock()

    def _load_mock(self):
        from data.mock_data import (
            DEDUCTIONS, AGING, CUSTOMERS, RESOLUTION_HISTORY,
            DEDUCTION_TREND, ANALYST_PERFORMANCE
        )
        self._mock = {
            "deductions": DEDUCTIONS,
            "aging": AGING,
            "customers": CUSTOMERS,
            "resolution_history": RESOLUTION_HISTORY,
            "deduction_trend": DEDUCTION_TREND,
            "analyst_performance": ANALYST_PERFORMANCE,
        }

    def get_deductions(self, analyst_filter=None, status=None, min_days_open=None,
                       customer_id=None, min_amount=None, category=None,
                       deduction_type=None):
        df = self._mock["deductions"].copy()
        if analyst_filter:
            df = df[df["assigned_analyst"] == analyst_filter]
        if status:
            df = df[df["status"].str.lower() == status.lower()]
        if min_days_open:
            df = df[df["days_open"] >= min_days_open]
        if customer_id:
            df = df[df["customer_id"] == customer_id]
        if min_amount:
            df = df[df["amount"] >= min_amount]
        if category:
            df = df[df["category"].str.lower() == category.lower()]
        if deduction_type:
            df = df[df["deduction_type"] == deduction_type]
        return df.sort_values("days_open", ascending=False).reset_index(drop=True)

    def get_aging_summary(self, customer_id=None, analyst_filter=None):
        df = self._mock["aging"].copy()
        if customer_id:
            df = df[df["customer_id"] == customer_id]
        if analyst_filter:
            ded = self._mock["deductions"]
            assigned_custs = ded[ded["assigned_analyst"] == analyst_filter]["customer_id"].unique()
            df = df[df["customer_id"].isin(assigned_custs)]
        return df

    def get_customers(self, risk_level=None, analyst_filter=None):
        df = self._mock["customers"].copy()
        if risk_level:
            df = df[df["risk_level"] == risk_level]
        if analyst_filter:
            ded = self._mock["deductions"]
            assigned_custs = ded[ded["assigned_analyst"] == analyst_filter]["customer_id"].unique()
            df = df[df["customer_id"].isin(assigned_custs)]
        return df

    def get_resolution_history(self, analyst_filter=None, deduction_type=None):
        df = self._mock["resolution_history"].copy()
        if analyst_filter:
            df = df[df["analyst"] == analyst_filter]
        if deduction_type:
            df = df[df["deduction_type"] == deduction_type]
        return df

    def get_overdue_summary(self, analyst_filter=None):
        deductions = self.get_deductions(analyst_filter=analyst_filter)
        open_ded = deductions[~deductions["status"].isin(["Approved", "Denied", "Written Off"])]
        return {
            "total_open_amount": round(open_ded["amount"].sum(), 2),
            "total_open_deductions": len(open_ded),
            "critical_count": len(open_ded[open_ded["days_open"] > 90]),
            "high_count": len(open_ded[(open_ded["days_open"] > 60) & (open_ded["days_open"] <= 90)]),
            "medium_count": len(open_ded[(open_ded["days_open"] > 30) & (open_ded["days_open"] <= 60)]),
            "low_count": len(open_ded[open_ded["days_open"] <= 30]),
            "trade_amount": round(open_ded[open_ded["category"] == "Trade"]["amount"].sum(), 2),
            "nontrade_amount": round(open_ded[open_ded["category"] == "Non-Trade"]["amount"].sum(), 2),
            "predicted_invalid_count": len(open_ded[~open_ded["predicted_valid"]]),
            "nearing_deadline": len(open_ded[(open_ded["days_to_deadline"] > 0) & (open_ded["days_to_deadline"] <= 7)]),
            "missing_backup_count": len(open_ded[~open_ded["has_claim_copy"]]),
        }

    def get_priority_deductions(self, analyst_filter=None, top_n=20):
        deductions = self.get_deductions(analyst_filter=analyst_filter)
        open_ded = deductions[~deductions["status"].isin(["Approved", "Denied", "Written Off"])]
        if open_ded.empty:
            return open_ded

        customers = self.get_customers()
        if "risk_level" not in open_ded.columns:
            open_ded = open_ded.merge(
                customers[["customer_id", "risk_level"]], on="customer_id", how="left"
            )

        max_amount = open_ded["amount"].max() if len(open_ded) > 0 else 1

        def score(row):
            s = 0
            # Aging score
            if row["days_open"] > 90:
                s += PRIORITY_SCORES["critical"]
            elif row["days_open"] > 60:
                s += PRIORITY_SCORES["high"]
            elif row["days_open"] > 30:
                s += PRIORITY_SCORES["medium"]
            else:
                s += PRIORITY_SCORES["low"]
            # High value uplift
            s += (row["amount"] / max_amount) * HIGH_VALUE_UPLIFT
            # Deadline proximity
            if row.get("days_to_deadline", 999) <= 7:
                s += DEADLINE_PROXIMITY_UPLIFT
            elif row.get("days_to_deadline", 999) <= 15:
                s += DEADLINE_PROXIMITY_UPLIFT * 0.5
            # Predicted invalid = higher priority (worth recovering)
            if not row.get("predicted_valid", True):
                s += INVALID_PREDICTION_UPLIFT
            # Repeat offender customers
            if row.get("risk_level") == "High":
                s += REPEAT_OFFENDER_UPLIFT
            return round(s, 2)

        open_ded = open_ded.copy()
        open_ded["priority_score"] = open_ded.apply(score, axis=1)
        open_ded["priority"] = open_ded["priority_score"].apply(
            lambda s: "Critical" if s >= 100 else "High" if s >= 75 else "Medium" if s >= 50 else "Low"
        )
        return open_ded.sort_values("priority_score", ascending=False).head(top_n).reset_index(drop=True)

    def get_deduction_trends(self):
        return self._mock["deduction_trend"].copy()

    def get_analyst_performance(self):
        return self._mock["analyst_performance"].copy()

    def get_win_rate_by_type(self):
        """Get win rate broken down by deduction type."""
        history = self._mock["resolution_history"]
        rows = []
        for ded_type in history["deduction_type"].unique():
            type_data = history[history["deduction_type"] == ded_type]
            wins = len(type_data[type_data["outcome"].isin(["recovered", "partial_recovery"])])
            total = len(type_data)
            recovered = type_data["recovered_amount"].sum()
            total_amt = type_data["amount"].sum()
            rows.append({
                "deduction_type": ded_type,
                "total_cases": total,
                "wins": wins,
                "win_rate": round(wins / max(total, 1) * 100, 1),
                "recovery_rate": round(recovered / max(total_amt, 1) * 100, 1),
                "avg_days_to_resolve": round(type_data["days_to_resolve"].mean(), 1),
            })
        return pd.DataFrame(rows).sort_values("win_rate", ascending=False).reset_index(drop=True)

    def get_backup_status_summary(self, analyst_filter=None):
        """Get summary of missing backup documents."""
        deductions = self.get_deductions(analyst_filter=analyst_filter)
        open_ded = deductions[~deductions["status"].isin(["Approved", "Denied", "Written Off"])]
        return {
            "total_open": len(open_ded),
            "missing_claim_copy": len(open_ded[~open_ded["has_claim_copy"]]),
            "missing_pod": len(open_ded[open_ded["deduction_type"].isin(["shortage", "damage"]) & ~open_ded["has_pod"]]),
            "missing_invoice": len(open_ded[~open_ded["has_invoice_copy"]]),
            "missing_promo_agreement": len(open_ded[(open_ded["category"] == "Trade") & ~open_ded["has_promo_agreement"]]),
        }

    def get_recovery_forecast(self, weeks=6):
        """Forecast recovery based on validity predictions and aging."""
        deductions = self.get_deductions()
        open_ded = deductions[~deductions["status"].isin(["Approved", "Denied", "Written Off"])]
        today = datetime.now().date()

        recovery_prob = {"0-30": 0.80, "31-60": 0.60, "61-90": 0.40, ">90": 0.15}
        rows = []
        for w in range(1, weeks + 1):
            week_date = today + timedelta(weeks=w)
            expected = 0
            for _, ded in open_ded.iterrows():
                if ded["predicted_valid"]:
                    continue  # Valid deductions won't be recovered
                d = ded["days_open"]
                bucket = "0-30" if d <= 30 else "31-60" if d <= 60 else "61-90" if d <= 90 else ">90"
                expected += ded["amount"] * recovery_prob[bucket] / weeks
            rows.append({
                "week": week_date.isoformat(),
                "expected_recovery": round(expected, 2),
                "optimistic": round(expected * 1.35, 2),
                "conservative": round(expected * 0.65, 2),
            })
        return pd.DataFrame(rows)

    def get_customers_above_threshold(self, min_amount, analyst_filter=None):
        deductions = self.get_deductions(analyst_filter=analyst_filter)
        grouped = deductions.groupby(["customer_id", "customer_name"]).agg(
            total_deductions_amount=("amount", "sum"),
            deduction_count=("deduction_id", "count"),
            max_days_open=("days_open", "max"),
        ).reset_index()
        return grouped[grouped["total_deductions_amount"] >= min_amount].sort_values(
            "total_deductions_amount", ascending=False
        ).reset_index(drop=True)
