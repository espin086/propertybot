"""One property in, rehab cost and returns out.

A port of the 2022 ROI Lambda, which read a listing, chose the repairs from the home's
condition, priced them and passed the total to the investment calculator. The listing,
the rent estimate and the after-repair value came from live services then; here they are
inputs, so the calculation runs offline and can be tested.
"""

from __future__ import annotations

from typing import Any

from propertybot.core.rehab import rehab_estimate
from propertybot.core.returns import investment_returns

REQUIRED = ("purchase_price", "monthly_rent", "bathrooms", "after_repair_value")
# What the 2022 service assumed when the caller gave nothing else.
DEFAULTS: dict[str, float] = {
    "square_feet": 1658,
    "annual_property_taxes": 0,
    "annual_insurance": 0,
    "annual_water_garbage_lawn": 63.18,
    "vacancy_percent": 5,
    "maintenance_percent": 5,
    "management_fee_percent": 10,
    "loan_term_months": 360,
    "interest_rate_percent": 4.2,
    "closing_cost_percent": 6,
}
LOAN_TO_PRICE = 0.75


def analyze_property(listing: dict[str, Any]) -> dict[str, Any]:
    """Return the rehab estimate and the investment returns for one listing.

    Required keys: ``purchase_price``, ``monthly_rent``, ``bathrooms`` and
    ``after_repair_value``. Optional keys: ``condition`` (``modern/remodeled``,
    ``old/dated`` or ``destroyed/mess``), ``description_tags``, ``loan_amount`` (75 percent
    of the price when absent) and every key of ``DEFAULTS``. Raises ``ValueError`` when a
    required key is missing or a value is not a number.
    """
    missing = [key for key in REQUIRED if key not in listing]
    if missing:
        raise ValueError(f"missing inputs: {', '.join(missing)}")
    try:
        values = {key: float(listing.get(key, default)) for key, default in DEFAULTS.items()}
        price = float(listing["purchase_price"])
        bathrooms = float(listing["bathrooms"])
        loan = float(listing.get("loan_amount", int(price * LOAN_TO_PRICE)))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"every amount must be a number: {exc}") from exc
    rehab = rehab_estimate(
        values.pop("square_feet"),
        bathrooms,
        listing.get("condition"),
        tuple(listing.get("description_tags", ())),
    )
    returns = investment_returns(
        {
            **values,
            "purchase_price": price,
            "monthly_rent": listing["monthly_rent"],
            "after_repair_value": listing["after_repair_value"],
            "rehab_cost": rehab["total_cost"],
            "loan_amount": loan,
        }
    )
    return {"rehab": rehab, "returns": returns}
