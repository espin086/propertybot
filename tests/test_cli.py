"""CLI adapter tests. Behaviour lives in core; these check wiring only."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
from typer.testing import CliRunner

from propertybot import __version__
from propertybot.cli.main import app

runner = CliRunner()


def test_version_flag() -> None:
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert __version__ in result.stdout


def test_hello_default() -> None:
    result = runner.invoke(app, ["hello"])
    assert result.exit_code == 0
    assert "Hello, world." in result.stdout


def test_hello_empty_name_is_usage_error() -> None:
    result = runner.invoke(app, ["hello", "   "])
    assert result.exit_code == 2


def test_serve_defaults_to_loopback(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[dict[str, object]] = []
    monkeypatch.setattr("uvicorn.run", lambda app, **kw: calls.append({"app": app, **kw}))
    result = runner.invoke(app, ["serve"])
    assert result.exit_code == 0
    assert calls[0]["host"] == "127.0.0.1"
    assert calls[0]["port"] == 8000


def test_serve_passes_host_and_port(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[dict[str, object]] = []
    monkeypatch.setattr("uvicorn.run", lambda app, **kw: calls.append(kw))
    result = runner.invoke(app, ["serve", "--host", "0.0.0.0", "--port", "9000"])  # noqa: S104
    assert result.exit_code == 0
    assert calls[0] == {"host": "0.0.0.0", "port": 9000}  # noqa: S104


def test_serve_without_api_extra_exits_3_with_install_line(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setitem(sys.modules, "uvicorn", None)
    result = runner.invoke(app, ["serve"])
    assert result.exit_code == 3
    assert 'uv tool install "propertybot[api]"' in result.output
    assert 'pip install "propertybot[api]"' in result.output


def test_mcp_without_extra_exits_3_with_install_line(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "propertybot.mcp_server.server", None)
    result = runner.invoke(app, ["mcp"])
    assert result.exit_code == 3
    assert 'uv tool install "propertybot[mcp]"' in result.output
    assert 'pip install "propertybot[mcp]"' in result.output


def test_tui_without_extra_exits_3_with_install_line(monkeypatch: pytest.MonkeyPatch) -> None:
    """Scenario: The extra is missing."""
    monkeypatch.setitem(sys.modules, "propertybot.tui.app", None)
    result = runner.invoke(app, ["tui"])
    assert result.exit_code == 3
    assert 'uv tool install "propertybot[tui]"' in result.output
    assert 'pip install "propertybot[tui]"' in result.output


@pytest.mark.parametrize(("args", "light"), [(["tui"], False), (["tui", "--light"], True)])
def test_tui_builds_the_app_in_the_chosen_theme_and_runs_it(
    monkeypatch: pytest.MonkeyPatch, args: list[str], light: bool
) -> None:
    """Scenario: The command opens the app."""
    from propertybot.tui import app as screen
    from propertybot.tui.theme import DARK, LIGHT

    started: list[str] = []
    monkeypatch.setattr(screen.TuiApp, "run", lambda self: started.append(self.theme))
    result = runner.invoke(app, args)
    assert result.exit_code == 0
    assert started == [LIGHT if light else DARK]


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def test_analyze_prints_the_librarys_answer_for_the_example_listing() -> None:
    """Scenario: The command line analyzes a listing file."""
    from propertybot import analyze_property

    listing = EXAMPLES / "listing.json"
    result = runner.invoke(app, ["analyze", str(listing)])
    assert result.exit_code == 0
    assert json.loads(result.stdout) == analyze_property(json.loads(listing.read_text()))


def test_photo_labels_prints_the_librarys_answer_for_the_example_photos() -> None:
    """Scenario: The command line scores a photo label file."""
    result = runner.invoke(app, ["photo-labels", str(EXAMPLES / "photos.json")])
    assert result.exit_code == 0
    assert json.loads(result.stdout) == {
        "kitchen": {"cabinets": -140.0, "floor": 90.0},
        "bathroom": {"sink": 75.5},
    }


def test_analyze_and_photo_labels_report_bad_files_as_usage_errors(tmp_path: Path) -> None:
    """Scenario: A missing, malformed or incomplete file exits 2 with the reason."""
    broken = tmp_path / "broken.json"
    broken.write_text("{not json")
    incomplete = tmp_path / "incomplete.json"
    incomplete.write_text('{"purchase_price": 1}')
    for args in (
        ["analyze", str(tmp_path / "absent.json")],
        ["analyze", str(broken)],
        ["analyze", str(incomplete)],
        ["photo-labels", str(broken)],
    ):
        result = runner.invoke(app, args)
        assert result.exit_code == 2, args
        assert "error:" in result.stdout
