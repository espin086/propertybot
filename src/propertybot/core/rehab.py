"""Rehab cost of a home from its size and its condition.

A port of two 2022 Lambdas: the one that chose which repairs a home needs from the
condition the photo and text models assigned, and the one that priced those repairs.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

from propertybot.core.prices import SAMPLE_PRICES

Task = tuple[str, str]
PriceTable = Mapping[Task, tuple[str, float, float]]

MODERN = "modern/remodeled"
DATED = "old/dated"
DESTROYED = "destroyed/mess"
CONDITIONS = (MODERN, DATED, DESTROYED)

# Which measured quantity each task is priced by.
UNITS_FOR_TASK: dict[Task, str] = {
    ("Exterior Painting", "Paint Exterior Trim"): "floor_sf",
    ("Exterior Painting", "Paint Exterior"): "floor_sf",
    ("Interior Painting", "Repaint"): "floor_sf",
    ("Carpentry", "Interior Door"): "doors",
    ("Electrical", "Replace Circuit Panel"): "circuit_panels",
    ("Cabinet Countertop", "Bathroom Vanities"): "bathroom_vanities",
    ("Cabinet Countertop", "Granite Countertops"): "countertop_sf",
    ("Cabinet Countertop", "Kitchen Cabinet"): "kitchen_cabinet_lf",
    ("Flooring", "Refinish Hardwood"): "refinish_hardwood_sf",
    ("Flooring", "Tile"): "floor_tile_sf",
    ("Flooring", "Vinyl Squares"): "vinyl_sf",
    ("HVAC", "Forced Air System"): "forced_air_systems",
    ("HVAC", "Furnace"): "furnaces",
    ("Roof", "Asphalt Shingles"): "roof_squares",
    ("Roof", "Wood Shingles"): "roof_squares",
    ("Landscaping", "Remove Trees"): "trees_to_remove",
    ("Landscaping", "Trim Trees"): "trees_to_trim",
    ("Landscaping", "Trim Bushes"): "bushes_to_trim",
    ("Plumbing", "Bathroom Sink"): "bathroom_sinks",
    ("Plumbing", "Build Tile Shower"): "tile_shower_sf",
    ("Plumbing", "Kitchen Sink"): "kitchen_sinks",
    ("Plumbing", "Tub"): "tubs",
    ("Plumbing", "Toilet"): "toilets",
}

DATED_REPAIRS: frozenset[Task] = frozenset(
    {
        ("Interior Painting", "Repaint"),
        ("Electrical", "Replace Circuit Panel"),
        ("Cabinet Countertop", "Granite Countertops"),
        ("Flooring", "Refinish Hardwood"),
        ("Flooring", "Tile"),
        ("Flooring", "Vinyl Squares"),
        ("Plumbing", "Bathroom Sink"),
        ("Plumbing", "Build Tile Shower"),
        ("Plumbing", "Kitchen Sink"),
        ("Plumbing", "Toilet"),
    }
)
NEVER_ASSUMED: frozenset[Task] = frozenset(
    {
        ("Roof", "Wood Shingles"),
        ("Landscaping", "Remove Trees"),
        ("Landscaping", "Trim Trees"),
        ("Landscaping", "Trim Bushes"),
    }
)
DESTROYED_REPAIRS: frozenset[Task] = frozenset(UNITS_FOR_TASK) - NEVER_ASSUMED

FORCED_AIR: Task = ("HVAC", "Forced Air System")
AIR_WORDS = ("forced air", "central air", "air_cond", "a/c", "ac")


def default_dimensions(square_feet: float, bathrooms: float) -> dict[str, float]:
    """Return the quantities the 2022 service assumed for a home of this size."""
    return {
        "floor_sf": square_feet,
        "roof_squares": square_feet / 100,
        "doors": 10,
        "countertop_sf": 75,
        "tile_shower_sf": 95,
        "refinish_hardwood_sf": 0.3 * square_feet,
        "floor_tile_sf": 0.3 * square_feet,
        "vinyl_sf": 0.4 * square_feet,
        "kitchen_cabinet_lf": 10,
        "tubs": bathrooms,
        "bathroom_sinks": bathrooms,
        "toilets": bathrooms,
        "bathroom_vanities": bathrooms,
        "kitchen_sinks": 1,
        "circuit_panels": 1,
        "forced_air_systems": 1,
        "furnaces": 1,
        "trees_to_remove": 0,
        "trees_to_trim": 0,
        "bushes_to_trim": 0,
    }


def repair_scope(condition: str | None, description_tags: Iterable[str] = ()) -> frozenset[Task]:
    """Return the repairs assumed for a condition.

    An unknown or missing condition is treated as ``old/dated``, as the original did. A
    listing description tag such as ``new forced air`` or ``old a/c`` then removes or adds
    the forced air system. A remodeled home needs nothing, whatever the tags say.
    """
    if condition == MODERN:
        return frozenset()
    scope = set(DESTROYED_REPAIRS if condition == DESTROYED else DATED_REPAIRS)
    for tag in description_tags:
        age, subject = tag[:3], tag[4:]
        if subject not in AIR_WORDS:
            continue
        if age == "new":
            scope.discard(FORCED_AIR)
        elif age == "old":
            scope.add(FORCED_AIR)
    return frozenset(scope)


def price_repairs(
    dimensions: Mapping[str, float],
    repairs: Iterable[Task],
    prices: PriceTable = SAMPLE_PRICES,
) -> dict[str, Any]:
    """Price each repair as units times labor plus material.

    A repair with no row in ``prices`` adds nothing to the total, as in the original, and
    is named under ``unpriced`` so the gap is visible. Raises ``ValueError`` for a task
    this module does not know or a quantity that is missing.
    """
    line_items: list[dict[str, Any]] = []
    unpriced: list[str] = []
    total = 0.0
    for task in sorted(repairs):
        if task not in UNITS_FOR_TASK:
            raise ValueError(f"unknown repair: {task[0]}: {task[1]}")
        quantity = UNITS_FOR_TASK[task]
        if quantity not in dimensions:
            raise ValueError(f"missing dimension: {quantity}")
        if task not in prices:
            unpriced.append(f"{task[0]}: {task[1]}")
            continue
        job_unit, labor, material = prices[task]
        units = float(dimensions[quantity])
        cost = units * (labor + material)
        total += cost
        line_items.append(
            {
                "category": task[0],
                "task": task[1],
                "job_unit": job_unit,
                "labor": labor,
                "material": material,
                "units": units,
                "cost": cost,
            }
        )
    return {"line_items": line_items, "unpriced": unpriced, "total_cost": total}


def rehab_estimate(
    square_feet: float,
    bathrooms: float,
    condition: str | None,
    description_tags: Iterable[str] = (),
    prices: PriceTable = SAMPLE_PRICES,
) -> dict[str, Any]:
    """Return the rehab cost of a home from its size, bathrooms and condition."""
    if square_feet <= 0:
        raise ValueError("square_feet must be greater than zero")
    used = condition if condition in CONDITIONS else DATED
    estimate = price_repairs(
        default_dimensions(square_feet, bathrooms),
        repair_scope(used, description_tags),
        prices,
    )
    return {"condition": used, **estimate}
