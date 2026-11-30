"""Unit prices for rehab tasks.

The 2022 service read prices from a database table keyed by city. That table is not in any
repository. These twelve Cleveland prices are the ones printed in the worked example of
the original construction cost documentation, so they are real 2022 inputs, not estimates.
Tasks without a recovered price are listed in ``UNPRICED_TASKS``; pass your own table to
``price_repairs`` to price them.
"""

from __future__ import annotations

from typing import Final

# (category, task) -> (job unit, labor per unit, material per unit), US dollars.
SAMPLE_PRICES: Final[dict[tuple[str, str], tuple[str, float, float]]] = {
    ("Cabinet Countertop", "Bathroom Vanities"): ("Per Vanity", 100.0, 400.0),
    ("Cabinet Countertop", "Granite Countertops"): ("Per SF", 50.0, 0.0),
    ("Cabinet Countertop", "Kitchen Cabinet"): ("Per LF", 60.0, 250.0),
    ("Carpentry", "Interior Door"): ("Per Door", 50.0, 90.0),
    ("Flooring", "Tile"): ("Per SF", 6.0, 10.0),
    ("Flooring", "Vinyl Squares"): ("Per SF", 1.5, 2.0),
    ("Interior Painting", "Repaint"): ("Per Floor SF", 2.25, 0.0),
    ("Plumbing", "Bathroom Sink"): ("Per Sink", 80.0, 60.0),
    ("Plumbing", "Build Tile Shower"): ("Per SF", 30.0, 10.0),
    ("Plumbing", "Kitchen Sink"): ("Per Sink", 100.0, 150.0),
    ("Plumbing", "Tub"): ("Per Tub", 500.0, 600.0),
    ("Plumbing", "Toilet"): ("Per Toilet", 150.0, 200.0),
}

UNPRICED_TASKS: Final[tuple[tuple[str, str], ...]] = (
    ("Exterior Painting", "Paint Exterior Trim"),
    ("Exterior Painting", "Paint Exterior"),
    ("Electrical", "Replace Circuit Panel"),
    ("Flooring", "Refinish Hardwood"),
    ("HVAC", "Forced Air System"),
    ("HVAC", "Furnace"),
    ("Roof", "Asphalt Shingles"),
    ("Roof", "Wood Shingles"),
    ("Landscaping", "Remove Trees"),
    ("Landscaping", "Trim Trees"),
    ("Landscaping", "Trim Bushes"),
)
