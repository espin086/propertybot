"""Loan arithmetic used by every return calculation."""

from __future__ import annotations


def monthly_payment(principal: float, annual_rate_percent: float, term_months: float) -> float:
    """Return the level monthly payment of principal and interest.

    ``annual_rate_percent`` is a percentage (4.2, not 0.042). A zero rate spreads the
    principal evenly over the term.
    """
    if term_months <= 0:
        raise ValueError("term_months must be greater than zero")
    rate = annual_rate_percent / 1200
    if rate == 0:
        return principal / term_months
    return float(principal * rate / (1 - (1 + rate) ** -term_months))


def fifty_percent_rule(monthly_mortgage: float, expected_rent: float) -> float:
    """Return the rough monthly cash flow when half the rent goes to operating costs."""
    return 0.5 * expected_rent - monthly_mortgage
