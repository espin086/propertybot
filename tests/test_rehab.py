"""Rehab cost is tested against the worked example in the 2022 construction cost docs.

The dimensions, repairs, line costs and total below are copied from "Input 01" and
"Output 01" of ``docs/original/Construction-Cost-Docs.md``.
"""

from __future__ import annotations

import pytest

from propertybot.core.prices import SAMPLE_PRICES, UNPRICED_TASKS
from propertybot.core.rehab import (
    DATED,
    DATED_REPAIRS,
    DESTROYED,
    DESTROYED_REPAIRS,
    FORCED_AIR,
    MODERN,
    UNITS_FOR_TASK,
    default_dimensions,
    price_repairs,
    rehab_estimate,
    repair_scope,
)

DOC_DIMENSIONS = {
    **default_dimensions(2737, 2),
    "doors": 10,
    "countertop_sf": 250,
    "tile_shower_sf": 10,
    "refinish_hardwood_sf": 0,
    "kitchen_cabinet_lf": 20,
    "bathroom_vanities": 5,
    "floor_tile_sf": 737,
    "vinyl_sf": 2000,
}
DOC_REPAIRS = [
    ("Interior Painting", "Repaint"),
    ("Carpentry", "Interior Door"),
    ("Cabinet Countertop", "Bathroom Vanities"),
    ("Cabinet Countertop", "Granite Countertops"),
    ("Cabinet Countertop", "Kitchen Cabinet"),
    ("Flooring", "Tile"),
    ("Flooring", "Vinyl Squares"),
    ("Plumbing", "Bathroom Sink"),
    ("Plumbing", "Build Tile Shower"),
    ("Plumbing", "Kitchen Sink"),
    ("Plumbing", "Tub"),
    ("Plumbing", "Toilet"),
]
DOC_COSTS = {
    "Bathroom Vanities": 2500,
    "Granite Countertops": 12500,
    "Kitchen Cabinet": 6200,
    "Interior Door": 1400,
    "Tile": 11792,
    "Vinyl Squares": 7000,
    "Repaint": 6158.25,
    "Bathroom Sink": 280,
    "Build Tile Shower": 400,
    "Kitchen Sink": 250,
    "Tub": 2200,
    "Toilet": 700,
}


def test_documented_example_totals_51380_25() -> None:
    """Scenario: The documented rehab example totals 51,380.25."""
    result = price_repairs(DOC_DIMENSIONS, DOC_REPAIRS)
    assert result["total_cost"] == 51380.25
    assert {item["task"]: item["cost"] for item in result["line_items"]} == DOC_COSTS
    assert result["unpriced"] == []


def test_every_task_is_either_priced_or_listed_as_unpriced() -> None:
    assert set(SAMPLE_PRICES) | set(UNPRICED_TASKS) == set(UNITS_FOR_TASK)
    assert not set(SAMPLE_PRICES) & set(UNPRICED_TASKS)


def test_a_repair_without_a_price_is_named_and_adds_nothing() -> None:
    """Scenario: A repair without a price is named and adds nothing."""
    result = price_repairs(default_dimensions(1000, 1), [("HVAC", "Furnace")])
    assert result == {"line_items": [], "unpriced": ["HVAC: Furnace"], "total_cost": 0.0}


def test_a_caller_price_table_prices_the_gap() -> None:
    prices = {("HVAC", "Furnace"): ("Per Furnace", 1000.0, 2500.0)}
    result = price_repairs(default_dimensions(1000, 1), [("HVAC", "Furnace")], prices)
    assert result["total_cost"] == 3500


def test_unknown_repair_and_missing_dimension_are_rejected() -> None:
    with pytest.raises(ValueError, match="unknown repair"):
        price_repairs(default_dimensions(1000, 1), [("Roof", "Gold Leaf")])
    with pytest.raises(ValueError, match="missing dimension: tubs"):
        price_repairs({}, [("Plumbing", "Tub")])


def test_scope_by_condition() -> None:
    """Scenario: The condition chooses the repairs."""
    assert repair_scope(MODERN) == frozenset()
    assert repair_scope(DATED) == DATED_REPAIRS
    assert repair_scope(DESTROYED) == DESTROYED_REPAIRS
    assert repair_scope(None) == DATED_REPAIRS
    assert ("Roof", "Wood Shingles") not in DESTROYED_REPAIRS
    assert len(DATED_REPAIRS) == 10
    assert len(DESTROYED_REPAIRS) == 19


def test_description_tags_move_the_forced_air_system() -> None:
    """Scenario: A description tag moves the forced air system."""
    assert FORCED_AIR in repair_scope(DATED, ["old a/c"])
    assert FORCED_AIR not in repair_scope(DESTROYED, ["new central air"])
    assert repair_scope(DATED, ["new roof", "remodeled kitchen"]) == DATED_REPAIRS
    assert repair_scope(MODERN, ["old a/c"]) == frozenset()


def test_default_dimensions_scale_with_size_and_bathrooms() -> None:
    dims = default_dimensions(2000, 2)
    assert dims["floor_tile_sf"] == 600
    assert dims["refinish_hardwood_sf"] == 600
    assert dims["vinyl_sf"] == 800
    assert dims["roof_squares"] == 20
    assert dims["toilets"] == dims["tubs"] == dims["bathroom_sinks"] == 2


def test_estimate_for_a_dated_home_with_the_sample_prices() -> None:
    """1,000 sq ft, 1 bath, dated: the priced tasks sum by hand to 16,740."""
    result = rehab_estimate(1000, 1, DATED)
    # repaint 2250 + granite 3750 + tile 4800 + vinyl 1400
    # + bathroom sink 140 + tile shower 3800 + kitchen sink 250 + toilet 350
    assert result["total_cost"] == 16740
    assert result["condition"] == DATED
    assert result["unpriced"] == [
        "Electrical: Replace Circuit Panel",
        "Flooring: Refinish Hardwood",
    ]


def test_estimate_for_a_remodeled_home_is_zero_and_unknown_is_dated() -> None:
    assert rehab_estimate(1000, 1, MODERN)["total_cost"] == 0
    assert rehab_estimate(1000, 1, "unknown")["condition"] == DATED
    with pytest.raises(ValueError, match="square_feet"):
        rehab_estimate(0, 1, DATED)
