"""Returns are tested against the worked example in the 2022 calculator documentation.

Every expected number below is copied from "Output 01" of
``docs/original/Investment-Calculator-Docs.md``, which the deployed service produced.
"""

from __future__ import annotations

import pytest

from propertybot.core.mortgage import fifty_percent_rule, monthly_payment
from propertybot.core.returns import investment_returns

DOC_INPUT = {
    "purchase_price": "24750",
    "monthly_rent": "950",
    "annual_property_taxes": "735",
    "annual_insurance": "422",
    "annual_water_garbage_lawn": "1650",
    "vacancy_percent": "5",
    "maintenance_percent": "5",
    "management_fee_percent": "10",
    "after_repair_value": "65000",
    "rehab_cost": "30765",
    "loan_term_months": "360",
    "interest_rate_percent": "4.2",
    "loan_amount": "19800",
    "closing_cost_percent": "6",
}


def test_monthly_payment_matches_the_documented_loans() -> None:
    assert monthly_payment(48750, 4.2, 360) == pytest.approx(238.39587218534203)
    assert monthly_payment(19800, 4.2, 360) == pytest.approx(96.82540039527737)


def test_monthly_payment_without_interest_and_with_a_bad_term() -> None:
    assert monthly_payment(1200, 0, 12) == 100
    with pytest.raises(ValueError, match="term_months"):
        monthly_payment(1200, 4.2, 0)


def test_fifty_percent_rule() -> None:
    assert fifty_percent_rule(monthly_mortgage=400, expected_rent=1000) == 100


def test_cash_purchase_matches_the_documented_output() -> None:
    """Scenario: The documented cash purchase example is reproduced."""
    cash = investment_returns(DOC_INPUT)["cash_purchase"]
    assert cash["total_cash_outlay"] == 26250
    assert cash["net_expenses"] == 2817
    assert cash["annual_gross_income"] == 8583
    assert cash["monthly_gross_income"] == 715.25
    assert cash["annual_gross_return_percent"] == pytest.approx(34.67878787878788)
    assert cash["annual_net_income"] == 7443
    assert cash["monthly_net_income"] == 620.25
    assert cash["cash_on_cash_return_percent"] == pytest.approx(28.354285714285716)


def test_leverage_matches_the_documented_output() -> None:
    """Scenario: The documented leverage example is reproduced."""
    leverage = investment_returns(DOC_INPUT)["leverage"]
    assert leverage["down_payment"] == 7950
    assert leverage["monthly_principal_and_interest"] == pytest.approx(96.82540039527737)
    assert leverage["net_expenses"] == pytest.approx(3978.9048047433284)
    assert leverage["annual_gross_income"] == pytest.approx(7421.095195256672)
    assert leverage["monthly_gross_income"] == pytest.approx(618.4245996047226)
    assert leverage["annual_gross_return_percent"] == pytest.approx(93.34710937429776)
    assert leverage["annual_net_income"] == pytest.approx(6281.095195256672)
    assert leverage["cash_on_cash_return_percent"] == pytest.approx(79.00748673278832)


def test_brrrr_matches_the_documented_output() -> None:
    """Scenario: The documented BRRRR example is reproduced."""
    brrrr = investment_returns(DOC_INPUT)["brrrr"]
    assert brrrr["closing_cost"] == 1485
    assert brrrr["total_cash_outlay"] == 26235
    assert brrrr["loan_amount"] == 48750
    assert brrrr["net_expenses"] == pytest.approx(5677.7504662241045)
    assert brrrr["annual_gross_income"] == pytest.approx(5722.2495337758955)
    assert brrrr["purchase_rehab_closing"] == 57000
    assert brrrr["cash_left_in_deal"] == 8250
    assert brrrr["gross_cash_on_cash_return_percent"] == pytest.approx(69.3606004094048)
    assert brrrr["annual_net_income"] == pytest.approx(4582.2495337758955)
    assert brrrr["net_cash_on_cash_return_percent"] == pytest.approx(55.542418591222976)


def test_fix_and_flip_and_inputs_match_the_documented_output() -> None:
    """Scenario: The documented fix and flip example is reproduced."""
    result = investment_returns(DOC_INPUT)
    assert result["fix_and_flip"]["profit"] == 8000
    assert result["fix_and_flip"]["return_percent"] == pytest.approx(14.035087719298245)
    assert result["inputs"] == {
        "gross_rents": 11400,
        "annual_vacancy_expense": 570,
        "annual_maintenance_expense": 570,
        "annual_management_fee": 1140,
    }


def test_no_cash_left_in_the_deal_reports_no_percentage() -> None:
    """Scenario: No cash left in the deal reports no percentage.

    The original printed INFINITE when the refinance returned more than the cash put in.
    """
    brrrr = investment_returns({**DOC_INPUT, "after_repair_value": "90000"})["brrrr"]
    assert brrrr["cash_left_in_deal"] < 0
    assert brrrr["gross_cash_on_cash_return_percent"] is None
    assert brrrr["net_cash_on_cash_return_percent"] is None


def test_missing_and_non_numeric_inputs_are_rejected() -> None:
    """Scenario: An incomplete request is an error.

    The documented second example: an incomplete request is an error, not a result.
    """
    incomplete = {k: v for k, v in DOC_INPUT.items() if k != "annual_property_taxes"}
    with pytest.raises(ValueError, match="annual_property_taxes"):
        investment_returns(incomplete)
    with pytest.raises(ValueError, match="number"):
        investment_returns({**DOC_INPUT, "rehab_cost": ""})
