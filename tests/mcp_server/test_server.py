"""MCP adapter tests over the SDK's in-process client. No network, no subprocess."""

from __future__ import annotations

import inspect

import anyio
from mcp import Client
from mcp_types import TextContent

import propertybot
from propertybot import greet
from propertybot.mcp_server.server import build_server

EXEMPT: set[str] = set()


def _public_callables() -> dict[str, object]:
    named = {n: getattr(propertybot, n) for n in propertybot.__all__}
    return {n: o for n, o in named.items() if callable(o) and n not in EXEMPT}


def _run(coro_fn):  # type: ignore[no-untyped-def]
    return anyio.run(coro_fn)


def test_tools_mirror_public_api() -> None:
    async def go() -> list[tuple[str, str | None]]:
        async with Client(build_server()) as client:
            listed = await client.list_tools()
            return [(t.name, t.description) for t in listed.tools]

    tools = dict(_run(go))
    expected = _public_callables()
    assert set(tools) == set(expected)
    for name, fn in expected.items():
        first_line = inspect.getdoc(fn).splitlines()[0]  # type: ignore[union-attr]
        assert tools[name].splitlines()[0] == first_line  # type: ignore[union-attr]


def test_greet_tool_matches_library() -> None:
    async def go() -> tuple[bool, str]:
        async with Client(build_server()) as client:
            result = await client.call_tool("greet", {"name": "JJ"})
            block = result.content[0]
            assert isinstance(block, TextContent)
            return result.is_error, block.text

    is_error, text = _run(go)
    assert not is_error
    assert text == greet("JJ")


def test_blank_name_is_a_tool_error() -> None:
    async def go() -> tuple[bool, str, bool]:
        async with Client(build_server()) as client:
            bad = await client.call_tool("greet", {"name": "  "})
            block = bad.content[0]
            assert isinstance(block, TextContent)
            good = await client.call_tool("greet", {"name": "JJ"})  # server kept running
            return bad.is_error, block.text, good.is_error

    is_error, text, still_ok = _run(go)
    assert is_error
    assert "name must not be empty" in text
    assert not still_ok


def test_analyze_property_tool_matches_library() -> None:
    """Scenario: The MCP tool returns the library's answer."""
    import json

    from propertybot import analyze_property

    listing = {
        "purchase_price": 60000,
        "monthly_rent": 1100,
        "bathrooms": 1,
        "square_feet": 1000,
        "after_repair_value": 110000,
    }

    async def go() -> tuple[bool, str, bool]:
        async with Client(build_server()) as client:
            good = await client.call_tool("analyze_property", {"listing": listing})
            block = good.content[0]
            assert isinstance(block, TextContent)
            bad = await client.call_tool("analyze_property", {"listing": {"purchase_price": 1}})
            return good.is_error, block.text, bad.is_error

    is_error, text, bad_is_error = _run(go)
    assert not is_error
    assert json.loads(text) == analyze_property(listing)
    assert bad_is_error


def test_score_photo_labels_tool_matches_library() -> None:
    """Scenario: The MCP photo tool returns the library's answer."""
    import json

    photos = [{"room": "kitchen", "labels": [{"Name": "kitchen-floor-nice", "Confidence": 90}]}]

    async def go() -> tuple[bool, str]:
        async with Client(build_server()) as client:
            result = await client.call_tool("score_photo_labels", {"photos": photos})
            block = result.content[0]
            assert isinstance(block, TextContent)
            return result.is_error, block.text

    is_error, text = _run(go)
    assert not is_error
    assert json.loads(text) == {"kitchen": {"floor": 90.0}}
