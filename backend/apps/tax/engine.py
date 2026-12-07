"""
Deterministic India Income Tax & GST Estimation Engine.
Versioned per Financial Year. Never uses an LLM for arithmetic.
"""
from decimal import Decimal, ROUND_HALF_UP


TAX_RULES = {
    "2024-25": {
        "version": "IN-FY2024-25-v1",
        "new_slabs": [
            (Decimal("300000"), Decimal("0.00")),
            (Decimal("700000"), Decimal("0.05")),
            (Decimal("1000000"), Decimal("0.10")),
            (Decimal("1200000"), Decimal("0.15")),
            (Decimal("1500000"), Decimal("0.20")),
            (None, Decimal("0.30")),
        ],
        "new_rebate_limit": Decimal("700000"),
        "new_rebate_max": Decimal("25000"),
    },
    "2025-26": {
        "version": "IN-FY2025-26-v1",
        "new_slabs": [
            (Decimal("400000"), Decimal("0.00")),
            (Decimal("800000"), Decimal("0.05")),
            (Decimal("1200000"), Decimal("0.10")),
            (Decimal("1600000"), Decimal("0.15")),
            (Decimal("2000000"), Decimal("0.20")),
            (Decimal("2400000"), Decimal("0.25")),
            (None, Decimal("0.30")),
        ],
        "new_rebate_limit": Decimal("1200000"),
        "new_rebate_max": Decimal("60000"),
    },
}

OLD_SLABS = [
    (Decimal("250000"), Decimal("0.00")),
    (Decimal("500000"), Decimal("0.05")),
    (Decimal("1000000"), Decimal("0.20")),
    (None, Decimal("0.30")),
]


def _q(val: Decimal) -> Decimal:
    return val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _compute_slab_tax(taxable_income: Decimal, slabs):
    tax = Decimal("0.00")
    prev_limit = Decimal("0.00")
    slab_breakdown = []
    for upper, rate in slabs:
        if taxable_income <= prev_limit:
            break
        if upper is None:
            chunk = taxable_income - prev_limit
            label = f"Above ₹{int(prev_limit):,}"
        else:
            chunk = min(taxable_income, upper) - prev_limit
            label = f"₹{int(prev_limit):,} – ₹{int(upper):,}"
        slab_tax = _q(chunk * rate)
        tax += slab_tax
        slab_breakdown.append({"band": label, "rate_pct": float(rate * 100), "taxable_in_band": float(chunk), "tax": float(slab_tax)})
        if upper is None:
            break
        prev_limit = upper
    return _q(tax), slab_breakdown


def _surcharge_rate(taxable_income: Decimal, regime: str) -> Decimal:
    if taxable_income > Decimal("50000000"):
        return Decimal("0.25") if regime == "new" else Decimal("0.37")
    if taxable_income > Decimal("20000000"):
        return Decimal("0.25")
    if taxable_income > Decimal("10000000"):
        return Decimal("0.15")
    if taxable_income > Decimal("5000000"):
        return Decimal("0.10")
    return Decimal("0.00")


def calculate_india_tax(
    *,
    financial_year: str = "2025-26",
    regime: str = "new",
    residential_status: str = "resident",
    gross_business_receipts: Decimal = Decimal("0"),
    other_income: Decimal = Decimal("0"),
    eligible_business_expenses: Decimal = Decimal("0"),
    use_presumptive_44ada: bool = True,
    section_80c: Decimal = Decimal("0"),
    section_80d: Decimal = Decimal("0"),
    tds_credits: Decimal = Decimal("0"),
    advance_tax_paid: Decimal = Decimal("0"),
    gst_collected: Decimal = Decimal("0"),
    eligible_gst_itc: Decimal = Decimal("0"),
) -> dict:
    rules = TAX_RULES.get(financial_year, TAX_RULES["2025-26"])
    gross = max(Decimal("0"), Decimal(gross_business_receipts))
    other = max(Decimal("0"), Decimal(other_income))
    expenses = max(Decimal("0"), Decimal(eligible_business_expenses))

    review_flags = []
    # Section 44ADA applies to resident professionals up to ₹75,00,000 gross receipts (presuming cash receipts <= 5%)
    applied_44ada = False
    if use_presumptive_44ada and residential_status == "resident" and gross <= Decimal("7500000"):
        net_business_income = _q(gross * Decimal("0.50"))
        applied_44ada = True
    else:
        if use_presumptive_44ada and gross > Decimal("7500000"):
            review_flags.append("Gross receipts exceed ₹75,00,000 Section 44ADA limit; actual books & tax audit review required.")
        net_business_income = max(Decimal("0"), _q(gross - expenses))

    gross_total_income = net_business_income + other

    if regime == "old":
        capped_80c = min(Decimal("150000"), max(Decimal("0"), Decimal(section_80c)))
        capped_80d = min(Decimal("50000"), max(Decimal("0"), Decimal(section_80d)))
        total_deductions = capped_80c + capped_80d
        taxable_income = max(Decimal("0"), _q(gross_total_income - total_deductions))
        base_tax, slabs_detail = _compute_slab_tax(taxable_income, OLD_SLABS)
        rebate = min(base_tax, Decimal("12500")) if (residential_status == "resident" and taxable_income <= Decimal("500000")) else Decimal("0.00")
    else:
        total_deductions = Decimal("0.00")
        taxable_income = max(Decimal("0"), _q(gross_total_income))
        base_tax, slabs_detail = _compute_slab_tax(taxable_income, rules["new_slabs"])
        rebate = (
            min(base_tax, rules["new_rebate_max"])
            if (residential_status == "resident" and taxable_income <= rules["new_rebate_limit"])
            else Decimal("0.00")
        )

    tax_after_rebate = max(Decimal("0.00"), base_tax - rebate)
    s_rate = _surcharge_rate(taxable_income, regime)
    surcharge = _q(tax_after_rebate * s_rate)
    cess = _q((tax_after_rebate + surcharge) * Decimal("0.04"))
    total_income_tax = _q(tax_after_rebate + surcharge + cess)

    credits_total = _q(Decimal(tds_credits) + Decimal(advance_tax_paid))
    net_balance = _q(total_income_tax - credits_total)
    remaining_payable = max(Decimal("0.00"), net_balance)
    estimated_refund = max(Decimal("0.00"), -net_balance)

    # GST is tracked completely separately from Income Tax
    net_gst_payable = max(Decimal("0.00"), _q(Decimal(gst_collected) - Decimal(eligible_gst_itc)))
    if gross >= Decimal("2000000"):
        review_flags.append("Annual turnover >= ₹20,00,000: verify mandatory GST registration & LUT for exports.")

    return {
        "financial_year": financial_year,
        "regime": regime,
        "rule_version": rules["version"],
        "applied_section_44ada": applied_44ada,
        "gross_business_receipts": float(gross),
        "net_business_income": float(net_business_income),
        "other_income": float(other),
        "deductions_claimed": float(total_deductions),
        "taxable_income": float(taxable_income),
        "base_slab_tax": float(base_tax),
        "rebate_87a": float(rebate),
        "surcharge": float(surcharge),
        "health_education_cess_4pct": float(cess),
        "total_tax_liability": float(total_income_tax),
        "tds_credits": float(_q(Decimal(tds_credits))),
        "advance_tax_paid": float(_q(Decimal(advance_tax_paid))),
        "remaining_payable": float(remaining_payable),
        "estimated_refund": float(estimated_refund),
        "gst_summary": {
            "gst_collected": float(_q(Decimal(gst_collected))),
            "eligible_itc": float(_q(Decimal(eligible_gst_itc))),
            "net_gst_payable": float(net_gst_payable),
        },
        "slabs_breakdown": slabs_detail,
        "professional_review_flags": review_flags,
        "disclaimer": "Informational tax estimate only — not a substitute for professional Chartered Accountant advice.",
    }
