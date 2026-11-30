"""propertybot: real estate investment analysis.

Estimates what a listed home costs to repair from its size and condition, computes the
return of buying it four ways (cash, leverage, BRRRR, fix and flip) and scores listing
photo labels by room.

The package root is the public Python API. Everything in ``__all__`` is supported;
the CLI, HTTP, MCP and terminal UI adapters call these names and nothing deeper.
"""

from propertybot.__about__ import __version__
from propertybot.core.analysis import analyze_property
from propertybot.core.greeting import greet
from propertybot.core.photos import score_photo_labels

__all__ = ["__version__", "analyze_property", "greet", "score_photo_labels"]
