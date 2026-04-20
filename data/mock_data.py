"""Realistic mock data for the Dispute/Deductions Management PoC.

Covers 25 diverse Indian companies across industries with realistic
deduction amounts, types, aging patterns, validity predictions, and
analyst assignments (D101=Falguni Sharma, D102=Arjun Singh).
"""

import pandas as pd
from datetime import datetime, timedelta
import random

random.seed(2026)

# --- Customer Master Data ---
CUSTOMERS = pd.DataFrame([
    # Retail & FMCG
    {"customer_id": "CUST-001", "customer_name": "FreshBasket Retail Pvt Ltd", "risk_level": "High", "payment_behavior": "Frequent Deductions", "email": "faaalguniii10@gmail.com", "phone": "+91-8005966098", "industry": "Retail", "portal": "FreshBasket Vendor Portal"},
    {"customer_id": "CUST-002", "customer_name": "MegaMart Stores India", "risk_level": "High", "payment_behavior": "Frequent Deductions", "email": "faaalguniii10@gmail.com", "phone": "+91-8005966098", "industry": "Retail", "portal": "MegaMart Retail Link"},
    {"customer_id": "CUST-003", "customer_name": "Spice Route Trading Co", "risk_level": "Medium", "payment_behavior": "Occasional Deductions", "email": "faaalguniii10@gmail.com", "phone": "+91-8005966098", "industry": "FMCG", "portal": "Spice Route Portal"},
    {"customer_id": "CUST-004", "customer_name": "Urban Threads Fashion", "risk_level": "Medium", "payment_behavior": "Occasional Deductions", "email": "faaalguniii10@gmail.com", "phone": "+91-8005966098", "industry": "Retail", "portal": None},

    # Manufacturing & Industrial
    {"customer_id": "CUST-005", "customer_name": "Bharat Heavy Electricals", "risk_level": "Low", "payment_behavior": "Rare Deductions", "email": "faaalguniii10@gmail.com", "phone": "+91-8005966098", "industry": "Manufacturing", "portal": None},
    {"customer_id": "CUST-006", "customer_name": "Precision Auto Components", "risk_level": "High", "payment_behavior": "Frequent Deductions", "email": "faaalguniii10@gmail.com", "phone": "+91-8005966098", "industry": "Manufacturing", "portal": None},
    {"customer_id": "CUST-007", "customer_name": "Steelcraft Industries", "risk_level": "Medium", "payment_behavior": "Occasional Deductions", "email": "faaalguniii10@gmail.com", "phone": "+91-8005966098", "industry": "Manufacturing", "portal": None},

    # Pharma & Healthcare
    {"customer_id": "CUST-008", "customer_name": "MedLife Pharmaceuticals", "risk_level": "High", "payment_behavior": "Frequent Deductions", "email": "faaalguniii10@gmail.com", "phone": "+91-8005966098", "industry": "Pharma", "portal": "MedLife Vendor Hub"},
    {"customer_id": "CUST-009", "customer_name": "Sanjivani Healthcare", "risk_level": "Low", "payment_behavior": "Rare Deductions", "email": "faaalguniii10@gmail.com", "phone": "+91-8005966098", "industry": "Healthcare", "portal": None},
    {"customer_id": "CUST-010", "customer_name": "AyurVeda Naturals", "risk_level": "Medium", "payment_behavior": "Occasional Deductions", "email": "faaalguniii10@gmail.com", "phone": "+91-8005966098", "industry": "Pharma", "portal": None},

    # Construction & Real Estate
    {"customer_id": "CUST-011", "customer_name": "Skyline Constructions Ltd", "risk_level": "High", "payment_behavior": "Frequent Deductions", "email": "faaalguniii10@gmail.com", "phone": "+91-8005966098", "industry": "Construction", "portal": None},
    {"customer_id": "CUST-012", "customer_name": "Metro Infrastructure Corp", "risk_level": "Medium", "payment_behavior": "Occasional Deductions", "email": "faaalguniii10@gmail.com", "phone": "+91-8005966098", "industry": "Construction", "portal": None},

    # Logistics & Transport
    {"customer_id": "CUST-013", "customer_name": "SwiftMove Logistics", "risk_level": "Low", "payment_behavior": "Rare Deductions", "email": "faaalguniii10@gmail.com", "phone": "+91-8005966098", "industry": "Logistics", "portal": None},
    {"customer_id": "CUST-014", "customer_name": "TransIndia Freight Services", "risk_level": "Medium", "payment_behavior": "Occasional Deductions", "email": "faaalguniii10@gmail.com", "phone": "+91-8005966098", "industry": "Logistics", "portal": None},

    # Energy & Utilities
    {"customer_id": "CUST-015", "customer_name": "GreenPower Energy Solutions", "risk_level": "Low", "payment_behavior": "Rare Deductions", "email": "faaalguniii10@gmail.com", "phone": "+91-8005966098", "industry": "Energy", "portal": None},
    {"customer_id": "CUST-016", "customer_name": "Surya Solar Systems", "risk_level": "High", "payment_behavior": "Frequent Deductions", "email": "faaalguniii10@gmail.com", "phone": "+91-8005966098", "industry": "Energy", "portal": None},

    # Financial Services
    {"customer_id": "CUST-017", "customer_name": "Pinnacle Capital Advisors", "risk_level": "Low", "payment_behavior": "Rare Deductions", "email": "faaalguniii10@gmail.com", "phone": "+91-8005966098", "industry": "Financial Services", "portal": None},
    {"customer_id": "CUST-018", "customer_name": "Trustwell Insurance Brokers", "risk_level": "Medium", "payment_behavior": "Occasional Deductions", "email": "faaalguniii10@gmail.com", "phone": "+91-8005966098", "industry": "Financial Services", "portal": None},

    # Hospitality & Food
    {"customer_id": "CUST-019", "customer_name": "Royal Orchid Hotels", "risk_level": "Medium", "payment_behavior": "Occasional Deductions", "email": "faaalguniii10@gmail.com", "phone": "+91-8005966098", "industry": "Hospitality", "portal": None},
    {"customer_id": "CUST-020", "customer_name": "Tandoor Express Chain", "risk_level": "High", "payment_behavior": "Frequent Deductions", "email": "faaalguniii10@gmail.com", "phone": "+91-8005966098", "industry": "Food & Beverage", "portal": None},

    # Education & EdTech
    {"customer_id": "CUST-021", "customer_name": "LearnSphere EdTech", "risk_level": "Low", "payment_behavior": "Rare Deductions", "email": "faaalguniii10@gmail.com", "phone": "+91-8005966098", "industry": "Education", "portal": None},
    {"customer_id": "CUST-022", "customer_name": "Vidya Global Academy", "risk_level": "Medium", "payment_behavior": "Occasional Deductions", "email": "faaalguniii10@gmail.com", "phone": "+91-8005966098", "industry": "Education", "portal": None},

    # Textiles
    {"customer_id": "CUST-023", "customer_name": "Rajasthan Textiles Mill", "risk_level": "High", "payment_behavior": "Frequent Deductions", "email": "faaalguniii10@gmail.com", "phone": "+91-8005966098", "industry": "Textiles", "portal": None},

    # IT Services
    {"customer_id": "CUST-024", "customer_name": "Zenith Infotech Pvt Ltd", "risk_level": "Medium", "payment_behavior": "Occasional Deductions", "email": "faaalguniii10@gmail.com", "phone": "+91-8005966098", "industry": "IT Services", "portal": None},
    {"customer_id": "CUST-025", "customer_name": "CloudNine Solutions", "risk_level": "Low", "payment_behavior": "Rare Deductions", "email": "faaalguniii10@gmail.com", "phone": "+91-8005966098", "industry": "IT Services", "portal": None},
])


# --- Deduction Types ---
DEDUCTION_TYPES = {
    # Trade deductions (planned/negotiated)
    "trade_promotion": {"category": "Trade", "label": "Trade Promotion", "avg_validity": 0.75},
    "rebate": {"category": "Trade", "label": "Rebate / Volume Discount", "avg_validity": 0.70},
    "coop_advertising": {"category": "Trade", "label": "Co-op Advertising / MDF", "avg_validity": 0.65},
    "slotting_fee": {"category": "Trade", "label": "Slotting Fee", "avg_validity": 0.80},

    # Non-trade deductions (operational/unplanned)
    "shortage": {"category": "Non-Trade", "label": "Shortage", "avg_validity": 0.45},
    "damage": {"category": "Non-Trade", "label": "Damaged Goods", "avg_validity": 0.50},
    "pricing": {"category": "Non-Trade", "label": "Pricing Discrepancy", "avg_validity": 0.40},
    "freight": {"category": "Non-Trade", "label": "Freight / Tax Error", "avg_validity": 0.35},
    "compliance_fine": {"category": "Non-Trade", "label": "OTIF / Compliance Fine", "avg_validity": 0.60},
    "unearned_discount": {"category": "Non-Trade", "label": "Unearned Discount", "avg_validity": 0.20},
    "returns": {"category": "Non-Trade", "label": "Returns", "avg_validity": 0.55},
}


def _compute_validity(ded_type_key, ded_type, cust, amount, amt_lo, amt_hi,
                      has_claim_copy, has_pod, has_invoice_copy, has_promo_agreement,
                      delivery_confirmed, price_matches_po, promo_exists_in_tpm,
                      discount_within_window, customer_claim_history_invalid_pct,
                      amount_matches_invoice_line):
    """
    Multi-factor validity scoring. Returns (score 0-1, predicted_valid bool, evidence dict).

    Score meaning:
      0.0 = certainly INVALID (company should deny and recover)
      1.0 = certainly VALID   (company should approve credit memo)

    Each factor pushes the score toward valid or invalid with a weight.
    """
    score = 0.50  # start neutral
    evidence = {}

    # ── Factor 1: Delivery confirmation (for shortage/damage claims) ──
    # Weight: 0.20 — POD is the strongest single piece of evidence
    if ded_type_key in ("shortage", "damage"):
        if delivery_confirmed:
            # POD shows full delivery → customer's shortage claim is likely false
            score -= 0.20
            evidence["delivery_check"] = "POD confirms full delivery — contradicts shortage/damage claim"
        else:
            score += 0.12
            evidence["delivery_check"] = "No delivery confirmation — claim may be legitimate"
    elif ded_type_key == "returns":
        if delivery_confirmed:
            score -= 0.05
            evidence["delivery_check"] = "Original delivery confirmed"
        else:
            score += 0.08
            evidence["delivery_check"] = "Delivery records unclear — return claim plausible"

    # ── Factor 2: Price verification (for pricing deductions) ──
    # Weight: 0.18
    if ded_type_key in ("pricing", "freight"):
        if price_matches_po:
            # Invoice price matches PO/contract → customer's pricing claim is wrong
            score -= 0.18
            evidence["price_check"] = "Invoice price matches PO/contract — pricing deduction unjustified"
        else:
            score += 0.15
            evidence["price_check"] = "Price mismatch found between invoice and PO — claim has merit"

    # ── Factor 3: Promo agreement verification (for trade deductions) ──
    # Weight: 0.20
    if ded_type["category"] == "Trade":
        if promo_exists_in_tpm:
            # Promotion exists in TPM system → trade deduction is likely valid
            score += 0.20
            evidence["promo_check"] = "Promotion agreement found in TPM system — trade deduction supported"
        else:
            score -= 0.18
            evidence["promo_check"] = "No matching promotion in TPM — trade deduction unsupported"

    # ── Factor 4: Discount window check (for unearned discounts) ──
    # Weight: 0.22 — unearned discounts outside the window are clearly invalid
    if ded_type_key == "unearned_discount":
        if discount_within_window:
            score += 0.15
            evidence["discount_window"] = "Payment was within discount qualifying period"
        else:
            score -= 0.22
            evidence["discount_window"] = "Payment was OUTSIDE discount window — discount was not earned"

    # ── Factor 5: Customer claim history ──
    # Weight: 0.12 — repeat offenders with high invalid rates are less trustworthy
    if customer_claim_history_invalid_pct > 0.60:
        score -= 0.12
        evidence["customer_history"] = f"Customer has {customer_claim_history_invalid_pct:.0%} historically invalid claims — high repeat offender"
    elif customer_claim_history_invalid_pct > 0.40:
        score -= 0.05
        evidence["customer_history"] = f"Customer has {customer_claim_history_invalid_pct:.0%} historically invalid claims — moderate concern"
    elif customer_claim_history_invalid_pct < 0.15:
        score += 0.08
        evidence["customer_history"] = f"Customer has {customer_claim_history_invalid_pct:.0%} historically invalid claims — generally trustworthy"
    else:
        evidence["customer_history"] = f"Customer has {customer_claim_history_invalid_pct:.0%} historically invalid claims — average"

    # ── Factor 6: Amount pattern check ──
    # Weight: 0.08 — round numbers not matching invoices are suspicious
    if not amount_matches_invoice_line:
        score -= 0.08
        evidence["amount_check"] = "Deduction amount does not match any invoice line item — suspicious"
    else:
        score += 0.05
        evidence["amount_check"] = "Deduction amount matches an invoice line item"

    # ── Factor 7: Compliance fines — usually valid if OTIF data exists ──
    if ded_type_key == "compliance_fine":
        if random.random() < 0.55:
            score += 0.15
            evidence["compliance_check"] = "OTIF violation confirmed in shipment tracking — fine is justified"
        else:
            score -= 0.12
            evidence["compliance_check"] = "Shipment tracking shows on-time in-full delivery — fine is unjustified"

    # Clamp to 0.02 - 0.98
    score = round(min(0.98, max(0.02, score)), 2)
    predicted_valid = score > 0.50

    return score, predicted_valid, evidence


def _generate_deductions():
    """Generate realistic deduction data with multi-factor validity scoring."""
    today = datetime.now().date()
    analysts = ["D101", "D102"]
    rows = []

    industry_amounts = {
        "Retail": (8000, 250000),
        "FMCG": (12000, 200000),
        "Manufacturing": (20000, 500000),
        "Pharma": (15000, 300000),
        "Healthcare": (10000, 180000),
        "Construction": (50000, 800000),
        "Logistics": (10000, 200000),
        "Energy": (30000, 400000),
        "Financial Services": (15000, 350000),
        "Hospitality": (8000, 150000),
        "Food & Beverage": (5000, 120000),
        "Education": (5000, 100000),
        "Textiles": (15000, 300000),
        "IT Services": (10000, 250000),
    }

    # Customer-level claim history — high risk customers have more invalid claims historically
    cust_invalid_pct = {}
    for _, cust in CUSTOMERS.iterrows():
        if cust["risk_level"] == "High":
            cust_invalid_pct[cust["customer_id"]] = round(random.uniform(0.50, 0.80), 2)
        elif cust["risk_level"] == "Medium":
            cust_invalid_pct[cust["customer_id"]] = round(random.uniform(0.25, 0.50), 2)
        else:
            cust_invalid_pct[cust["customer_id"]] = round(random.uniform(0.05, 0.25), 2)

    deduction_id = 1
    for _, cust in CUSTOMERS.iterrows():
        if cust["risk_level"] == "High":
            num_deductions = random.randint(4, 8)
        elif cust["risk_level"] == "Medium":
            num_deductions = random.randint(2, 5)
        else:
            num_deductions = random.randint(1, 3)

        industry = cust.get("industry", "General")
        amt_lo, amt_hi = industry_amounts.get(industry, (10000, 200000))
        assigned_analyst = analysts[deduction_id % 2]

        for j in range(num_deductions):
            # Pick deduction type
            if industry in ("Retail", "FMCG"):
                ded_type_key = random.choice(list(DEDUCTION_TYPES.keys()))
            else:
                ded_type_key = random.choice(["shortage", "damage", "pricing", "freight",
                                               "compliance_fine", "unearned_discount", "returns",
                                               "trade_promotion", "rebate"])
            ded_type = DEDUCTION_TYPES[ded_type_key]

            # Aging distribution based on risk
            if cust["risk_level"] == "High":
                days_open = random.choices(
                    [random.randint(5, 30), random.randint(31, 60),
                     random.randint(61, 90), random.randint(91, 150)],
                    weights=[15, 20, 25, 40]
                )[0]
            elif cust["risk_level"] == "Medium":
                days_open = random.choices(
                    [random.randint(3, 30), random.randint(31, 60),
                     random.randint(61, 90), random.randint(91, 120)],
                    weights=[30, 35, 25, 10]
                )[0]
            else:
                days_open = random.choices(
                    [random.randint(1, 30), random.randint(31, 60),
                     random.randint(61, 90)],
                    weights=[55, 30, 15]
                )[0]

            created_date = today - timedelta(days=days_open)
            # Deadline spread
            if days_open <= 20:
                dispute_deadline = today + timedelta(days=random.randint(25, 70))
            elif days_open <= 45:
                dispute_deadline = today + timedelta(days=random.randint(5, 35))
            elif days_open <= 70:
                dispute_deadline = today + timedelta(days=random.randint(1, 15))
            else:
                if random.random() < 0.3:
                    dispute_deadline = today + timedelta(days=random.randint(1, 7))
                else:
                    dispute_deadline = today - timedelta(days=random.randint(1, 30))

            # Amount
            amount = round(random.uniform(amt_lo, amt_hi), 2)
            if random.random() < 0.3:
                amount = round(amount / 1000) * 1000

            # ── Generate underlying evidence data ──
            # These simulate what an ERP/TPM/carrier system would provide

            # Delivery: for shortage/damage, did the POD confirm full delivery?
            # High-risk customers more likely to file false shortage claims
            if cust["risk_level"] == "High":
                delivery_confirmed = random.random() < 0.70  # 70% we have proof it was delivered fine
            elif cust["risk_level"] == "Medium":
                delivery_confirmed = random.random() < 0.55
            else:
                delivery_confirmed = random.random() < 0.35  # low-risk rarely file false claims

            # Price: does invoice price match PO/contract?
            price_matches_po = random.random() < 0.65  # 65% of the time prices match

            # Promo: does a matching promotion exist in TPM system?
            if ded_type["category"] == "Trade":
                # Low-risk customers claiming trade deductions usually have real promos
                if cust["risk_level"] == "Low":
                    promo_exists_in_tpm = random.random() < 0.85
                elif cust["risk_level"] == "Medium":
                    promo_exists_in_tpm = random.random() < 0.60
                else:
                    promo_exists_in_tpm = random.random() < 0.40
            else:
                promo_exists_in_tpm = False

            # Discount window: was the payment within the qualifying period?
            discount_within_window = random.random() < 0.30  # most unearned discounts ARE outside window

            # Amount matches an invoice line item?
            amount_matches_invoice_line = random.random() < 0.55

            # Backup documents
            has_claim_copy = random.random() < 0.7
            has_pod = random.random() < 0.5 if ded_type_key in ("shortage", "damage") else False
            has_invoice_copy = random.random() < 0.8
            has_promo_agreement = random.random() < 0.6 if ded_type["category"] == "Trade" else False

            # ── Compute validity score from all factors ──
            validity_score, predicted_valid, evidence = _compute_validity(
                ded_type_key, ded_type, cust, amount, amt_lo, amt_hi,
                has_claim_copy, has_pod, has_invoice_copy, has_promo_agreement,
                delivery_confirmed, price_matches_po, promo_exists_in_tpm,
                discount_within_window, cust_invalid_pct[cust["customer_id"]],
                amount_matches_invoice_line,
            )

            # Status based on aging and processing
            if random.random() < 0.10:
                status = random.choice(["Approved", "Denied", "Written Off"])
            elif days_open > 90:
                status = random.choice(["Open", "Under Research", "Pending Approval", "Escalated"])
            elif days_open > 60:
                status = random.choice(["Open", "Under Research", "Pending Backup"])
            elif days_open > 30:
                status = random.choice(["Open", "Under Research", "Pending Backup", "Correspondence Sent"])
            else:
                status = random.choice(["New", "Open", "Under Research"])

            # Customer reason — pick one that makes sense for the type
            type_reasons = {
                "shortage": ["Short shipment", "Units missing from delivery", "Partial receipt only"],
                "damage": ["Damaged on receipt", "Goods arrived broken", "Quality rejection"],
                "pricing": ["Price mismatch", "Invoice price differs from PO", "Incorrect rate applied"],
                "freight": ["Freight overcharge", "Shipping cost error", "Tax miscalculation"],
                "compliance_fine": ["Late delivery penalty", "OTIF violation", "Compliance fine"],
                "unearned_discount": ["Early payment discount applied", "Unauthorized discount taken", "Discount period expired"],
                "returns": ["Product returned", "Defective goods returned", "Wrong item shipped"],
                "trade_promotion": ["Promotional allowance", "Scan-down claim", "Off-invoice promotion"],
                "rebate": ["Volume rebate", "Quarterly rebate claim", "Tiered discount rebate"],
                "coop_advertising": ["Advertising allowance", "Co-op marketing claim", "MDF reimbursement"],
                "slotting_fee": ["Slotting fee", "New product placement fee", "Shelf space charge"],
            }
            customer_reason = random.choice(type_reasons.get(ded_type_key, ["General deduction"]))

            related_invoice = f"INV-2026-{random.randint(1, 999):04d}"

            rows.append({
                "deduction_id": f"DED-2026-{deduction_id:04d}",
                "customer_id": cust["customer_id"],
                "customer_name": cust["customer_name"],
                "deduction_type": ded_type_key,
                "deduction_label": ded_type["label"],
                "category": ded_type["category"],
                "amount": amount,
                "created_date": created_date.isoformat(),
                "days_open": days_open,
                "dispute_deadline": dispute_deadline.isoformat(),
                "days_to_deadline": max(0, (dispute_deadline - today).days),
                "status": status,
                "assigned_analyst": assigned_analyst,
                "validity_score": validity_score,
                "predicted_valid": predicted_valid,
                "validity_evidence": evidence,
                "related_invoice": related_invoice,
                "has_claim_copy": has_claim_copy,
                "has_pod": has_pod,
                "has_invoice_copy": has_invoice_copy,
                "has_promo_agreement": has_promo_agreement,
                # Underlying data points (what the AI checked)
                "delivery_confirmed": delivery_confirmed if ded_type_key in ("shortage", "damage", "returns") else None,
                "price_matches_po": price_matches_po if ded_type_key in ("pricing", "freight") else None,
                "promo_exists_in_tpm": promo_exists_in_tpm if ded_type["category"] == "Trade" else None,
                "discount_within_window": discount_within_window if ded_type_key == "unearned_discount" else None,
                "amount_matches_invoice_line": amount_matches_invoice_line,
                "customer_invalid_history_pct": cust_invalid_pct[cust["customer_id"]],
                "reason_code": f"RC-{random.randint(100, 999)}",
                "customer_reason": customer_reason,
                "currency": "INR",
                "industry": industry,
                "correspondence_count": random.randint(0, 4),
            })
            deduction_id += 1

    return pd.DataFrame(rows)


DEDUCTIONS = _generate_deductions()


def _generate_aging():
    """Generate aging bucket summary from deductions."""
    rows = []
    for cust_id in CUSTOMERS["customer_id"]:
        cust_ded = DEDUCTIONS[DEDUCTIONS["customer_id"] == cust_id]
        for bucket, (lo, hi) in [("0-30", (0, 30)), ("31-60", (31, 60)),
                                  ("61-90", (61, 90)), (">90", (91, 9999))]:
            bucket_ded = cust_ded[(cust_ded["days_open"] >= lo) & (cust_ded["days_open"] <= hi)]
            if len(bucket_ded) > 0:
                rows.append({
                    "customer_id": cust_id,
                    "customer_name": cust_ded.iloc[0]["customer_name"],
                    "aging_bucket": bucket,
                    "total_amount": round(bucket_ded["amount"].sum(), 2),
                    "deduction_count": len(bucket_ded),
                })
    return pd.DataFrame(rows)


AGING = _generate_aging()


def _generate_resolution_history():
    """Generate historical resolution records for win rate analysis."""
    today = datetime.now().date()
    rows = []
    for i in range(200):
        resolved_date = today - timedelta(days=random.randint(1, 180))
        ded_type_key = random.choice(list(DEDUCTION_TYPES.keys()))
        ded_type = DEDUCTION_TYPES[ded_type_key]
        amount = round(random.uniform(5000, 300000), 2)

        outcome = random.choices(
            ["recovered", "approved_valid", "written_off", "partial_recovery"],
            weights=[30, 35, 15, 20]
        )[0]

        if outcome == "recovered":
            recovered_amount = amount
        elif outcome == "partial_recovery":
            recovered_amount = round(amount * random.uniform(0.3, 0.7), 2)
        else:
            recovered_amount = 0

        days_to_resolve = random.randint(5, 120)

        rows.append({
            "resolution_id": f"RES-{i+1:04d}",
            "deduction_type": ded_type_key,
            "category": ded_type["category"],
            "amount": amount,
            "outcome": outcome,
            "recovered_amount": recovered_amount,
            "resolved_date": resolved_date.isoformat(),
            "days_to_resolve": days_to_resolve,
            "analyst": random.choice(["D101", "D102"]),
        })
    return pd.DataFrame(rows)


RESOLUTION_HISTORY = _generate_resolution_history()


def _generate_weekly_deduction_trend():
    """Generate 12-week historical deduction trend."""
    today = datetime.now().date()
    total_open = DEDUCTIONS["amount"].sum()
    rows = []
    base = total_open * 0.75
    for week in range(12, 0, -1):
        week_date = today - timedelta(weeks=week)
        growth = 1 + (12 - week) * 0.015
        dip = random.uniform(0.92, 1.06) if week not in [9, 6, 3] else random.uniform(0.85, 0.92)
        value = base * growth * dip
        rows.append({"week": week_date.isoformat(), "total_open_deductions": round(value, 2)})
    rows.append({"week": today.isoformat(), "total_open_deductions": round(total_open, 2)})
    return pd.DataFrame(rows)


DEDUCTION_TREND = _generate_weekly_deduction_trend()


def _generate_analyst_performance():
    """Generate analyst performance KPIs."""
    rows = []
    for analyst_id in ["D101", "D102"]:
        analyst_ded = DEDUCTIONS[DEDUCTIONS["assigned_analyst"] == analyst_id]
        analyst_res = RESOLUTION_HISTORY[RESOLUTION_HISTORY["analyst"] == analyst_id]
        if analyst_ded.empty:
            continue

        total_recovered = analyst_res["recovered_amount"].sum()
        total_resolved_amount = analyst_res["amount"].sum()
        win_count = len(analyst_res[analyst_res["outcome"].isin(["recovered", "partial_recovery"])])

        rows.append({
            "analyst": analyst_id,
            "total_accounts": analyst_ded["customer_id"].nunique(),
            "total_deductions": len(analyst_ded),
            "total_open_amount": round(analyst_ded["amount"].sum(), 2),
            "avg_days_open": round(analyst_ded["days_open"].mean(), 1),
            "net_recovery_rate": round(total_recovered / max(total_resolved_amount, 1) * 100, 1),
            "win_rate": round(win_count / max(len(analyst_res), 1) * 100, 1),
            "deductions_resolved_this_week": random.randint(8, 25),
            "avg_days_to_resolve": round(analyst_res["days_to_resolve"].mean(), 1) if not analyst_res.empty else 0,
        })
    return pd.DataFrame(rows)


ANALYST_PERFORMANCE = _generate_analyst_performance()
