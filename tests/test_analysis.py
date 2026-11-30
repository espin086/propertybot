"""One listing in, rehab and returns out. Expected numbers are worked by hand below."""

from __future__ import annotations

import pytest

from propertybot.core.analysis import analyze_property

LISTING = {
    "purchase_price": 60000,
    "monthly_rent": 1100,
    "bathrooms": 1,
    "square_feet": 1000,
    "after_repair_value": 110000,
    "annual_property_taxes": 1200,
    "annual_insurance": 600,
    "condition": "old/dated",
}


def test_rehab_total_feeds_the_returns() -> None:
    """Scenario: The rehab total feeds the returns."""
    result = analyze_property(LISTING)
    # Dated, 1,000 sq ft, 1 bath with the sample prices: 16,740 (see tests/test_rehab.py).
    assert result["rehab"]["total_cost"] == 16740
    # BRRRR: price 60,000 + 6% closing 3,600 + rehab 16,740 = 80,340; loan 75% of 110,000.
    brrrr = result["returns"]["brrrr"]
    assert brrrr["purchase_rehab_closing"] == 80340
    assert brrrr["loan_amount"] == 82500
    assert brrrr["cash_left_in_deal"] == -2160
    assert brrrr["gross_cash_on_cash_return_percent"] is None
    # Fix and flip: 110,000 - 16,740 - 63,600 = 29,660.
    assert result["returns"]["fix_and_flip"]["profit"] == 29660


def test_defaults_match_the_2022_service() -> None:
    result = analyze_property(LISTING)
    leverage = result["returns"]["leverage"]
    assert leverage["loan_amount"] == 45000  # 75 percent of the price
    assert leverage["down_payment"] == 18000  # 15,000 + 1,500 escrow + 1,500 origination
    # Fixed costs: taxes 1,200 + insurance 600 + utilities 63.18 + fee 10 = 1,873.18.
    assert result["returns"]["cash_purchase"]["net_expenses"] == pytest.approx(1873.18)


def test_a_remodeled_home_needs_no_rehab() -> None:
    result = analyze_property({**LISTING, "condition": "modern/remodeled"})
    assert result["rehab"]["total_cost"] == 0
    assert result["returns"]["fix_and_flip"]["profit"] == 110000 - 63600


def test_missing_size_uses_the_original_default() -> None:
    listing = {k: v for k, v in LISTING.items() if k != "square_feet"}
    result = analyze_property(listing)
    repaint = next(i for i in result["rehab"]["line_items"] if i["task"] == "Repaint")
    assert repaint["units"] == 1658


def test_missing_and_bad_inputs_are_rejected() -> None:
    with pytest.raises(ValueError, match="after_repair_value"):
        analyze_property({"purchase_price": 1, "monthly_rent": 1, "bathrooms": 1})
    with pytest.raises(ValueError, match="number"):
        analyze_property({**LISTING, "purchase_price": "cheap"})
