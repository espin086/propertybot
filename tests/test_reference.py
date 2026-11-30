"""The reference copy of the 2022 code is safe to publish."""

from __future__ import annotations

import json
import re
from pathlib import Path

REFERENCE = Path(__file__).resolve().parents[1] / "reference"
TEXT_FILES = [p for p in REFERENCE.rglob("*") if p.is_file() and p.suffix != ".png"]
# AWS account numbers in resource names, live API Gateway and database hosts, and the two
# key formats that were hard-coded in the 2022 files.
FORBIDDEN = {
    "AWS account number": re.compile(
        r"(?:arn:aws:[a-z0-9-]*:[a-z0-9-]*:|amazonaws\.com/)(?!0{12})\d{12}"
    ),
    "API Gateway host": re.compile(r"\b[a-z0-9]{10}\.execute-api\."),
    "database host": re.compile(r"\b[a-z0-9-]+\.[a-z0-9]{12}\.[a-z0-9-]+\.rds\.amazonaws\.com"),
    "RapidAPI key": re.compile(r"\b[0-9a-f]{10}msh[0-9a-f]{15}p[0-9a-f]{6}jsn[0-9a-f]{12}\b"),
    "Zillow key": re.compile(r"\bX1-ZW[A-Za-z0-9_]{10,}"),
    "access key": re.compile(r"\bAKIA[A-Z0-9]{16}\b"),
}


def test_reference_has_files_to_check() -> None:
    assert len(TEXT_FILES) > 25


def test_reference_copy_carries_no_secrets_or_live_endpoints() -> None:
    """Scenario: The reference copy carries no secrets or live endpoints."""
    found = [
        f"{path.relative_to(REFERENCE)}: {name}"
        for path in TEXT_FILES
        for name, pattern in FORBIDDEN.items()
        if pattern.search(path.read_text())
    ]
    assert not found, found


def test_reference_notebooks_have_no_saved_outputs() -> None:
    """Scenario: Reference notebooks carry no downloaded data."""
    notebooks = list(REFERENCE.rglob("*.ipynb"))
    assert notebooks
    for notebook in notebooks:
        cells = json.loads(notebook.read_text())["cells"]
        with_output = [c for c in cells if c.get("outputs")]
        assert not with_output, notebook.name


def test_reference_leaves_out_the_agent_contact_collector() -> None:
    """Scenario: Code that collects personal contact details is not copied."""
    assert not list(REFERENCE.rglob("*agent_contact*"))
