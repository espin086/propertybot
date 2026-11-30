"""Returns of one rental property under three ways of buying it.

A port of the 2022 investment calculator Lambda. It reproduces that service's numbers,
including the behaviors listed under ``Known behaviors`` in ``docs/CALCULATORS.md``, so the
worked example in the original documentation is the test.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from propertybot.core.mortgage import fifty_percent_rule, monthly_payment

REQUIRED = (
    "purchase_price",
    "monthly_rent",
    "annual_property_taxes",
    "annual_insurance",
    "annual_water_garbage_lawn",
    "vacancy_percent",
    "maintenance_percent",
    "management_fee_percent",
    "after_repair_value",
    "rehab_cost",
    "loan_term_months",
    "interest_rate_percent",
    "loan_amount",
    "closing_cost_percent",
)
# The original service charged these flat amounts whatever the purchase price.
CASH_CLOSING_COST = 1500.0
ESCROW_FEES = 1500.0
LOAN_ORIGINATION_FEES = 1500.0
BRRRR_LOAN_TO_VALUE = 0.75


def _numbers(deal: Mapping[str, Any]) -> dict[str, float]:
    missing = [name for name in REQUIRED if name not in deal]
    if missing:
        raise ValueError(f"missing inputs: {', '.join(missing)}")
    try:
        return {name: float(deal[name]) for name in REQUIRED}
    except (TypeError, ValueError) as exc:
        raise ValueError(f"every input must be a number: {exc}") from exc


def _percent_of(part: float, whole: float) -> float | None:
    """Return ``part`` as a percentage of ``whole``; ``None`` when no cash is left in."""
    if whole <= 0:
        return None
    return part / whole * 100


def investment_returns(deal: Mapping[str, Any]) -> dict[str, Any]:
    """Return cash purchase, leverage, BRRRR and fix-and-flip results for one deal.

    Percent inputs are percentages (5, not 0.05). A cash-on-cash return of ``None`` means
    the refinance returned more than the cash put in, which the original reported as
    infinite. Raises ``ValueError`` when an input is missing or not a number.
    """
    n = _numbers(deal)
    price, rent = n["purchase_price"], n["monthly_rent"]
    arv, rehab = n["after_repair_value"], n["rehab_cost"]
    gross_rents = rent * 12
    vacancy = n["vacancy_percent"] * gross_rents / 100
    maintenance = n["maintenance_percent"] * gross_rents / 100
    fixed = (
        n["annual_property_taxes"]
        + n["annual_insurance"]
        + n["annual_water_garbage_lawn"]
        + n["management_fee_percent"]
    )

    closing = n["closing_cost_percent"] * price / 100
    brrrr_loan = arv * BRRRR_LOAN_TO_VALUE
    brrrr_payment = monthly_payment(brrrr_loan, n["interest_rate_percent"], n["loan_term_months"])
    brrrr_outlay = price + closing
    brrrr_gross = gross_rents - fixed - brrrr_payment * 12
    brrrr_all_in = brrrr_outlay + rehab
    cash_left = brrrr_all_in - brrrr_loan

    cash_outlay = price + CASH_CLOSING_COST
    cash_gross = gross_rents - fixed

    loan = n["loan_amount"]
    payment = monthly_payment(loan, n["interest_rate_percent"], n["loan_term_months"])
    down = ESCROW_FEES + LOAN_ORIGINATION_FEES + price - loan
    leverage_gross = gross_rents - fixed - payment * 12

    flip_profit = arv - rehab - brrrr_outlay
    return {
        "inputs": {
            "gross_rents": gross_rents,
            "annual_vacancy_expense": vacancy,
            "annual_maintenance_expense": maintenance,
            "annual_management_fee": n["management_fee_percent"] * gross_rents / 100,
        },
        "cash_purchase": {
            "closing_cost": CASH_CLOSING_COST,
            "total_cash_outlay": cash_outlay,
            "net_expenses": fixed,
            "annual_gross_income": cash_gross,
            "monthly_gross_income": cash_gross / 12,
            "annual_gross_return_percent": cash_gross * 100 / price,
            "annual_net_income": cash_gross - maintenance - vacancy,
            "monthly_net_income": (cash_gross - maintenance - vacancy) / 12,
            "cash_on_cash_return_percent": (cash_gross - maintenance - vacancy) / cash_outlay * 100,
        },
        "leverage": {
            "loan_amount": loan,
            "down_payment": down,
            "monthly_principal_and_interest": payment,
            "net_expenses": fixed + payment * 12,
            "annual_gross_income": leverage_gross,
            "monthly_gross_income": leverage_gross / 12,
            "annual_gross_return_percent": leverage_gross / down * 100,
            "annual_net_income": leverage_gross - maintenance - vacancy,
            "monthly_net_income": (leverage_gross - maintenance - vacancy) / 12,
            "cash_on_cash_return_percent": (leverage_gross - maintenance - vacancy) / down * 100,
            "fifty_percent_rule_monthly_cash_flow": fifty_percent_rule(payment, rent),
        },
        "brrrr": {
            "closing_cost": closing,
            "total_cash_outlay": brrrr_outlay,
            "loan_amount": brrrr_loan,
            "monthly_principal_and_interest": brrrr_payment,
            "net_expenses": fixed + brrrr_payment * 12,
            "annual_gross_income": brrrr_gross,
            "monthly_gross_income": brrrr_gross / 12,
            "purchase_rehab_closing": brrrr_all_in,
            "cash_left_in_deal": cash_left,
            "gross_cash_on_cash_return_percent": _percent_of(brrrr_gross, cash_left),
            "annual_net_income": brrrr_gross - maintenance - vacancy,
            "monthly_net_income": (brrrr_gross - maintenance - vacancy) / 12,
            "net_cash_on_cash_return_percent": _percent_of(
                brrrr_gross - maintenance - vacancy, cash_left
            ),
        },
        "fix_and_flip": {
            "profit": flip_profit,
            "return_percent": flip_profit / (rehab + brrrr_outlay) * 100,
        },
    }
