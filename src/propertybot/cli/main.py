"""Command-line entry point."""

from __future__ import annotations

import importlib
import json
from pathlib import Path
from types import ModuleType
from typing import Annotated

import typer
from rich.console import Console

from propertybot import __version__, analyze_property, greet, score_photo_labels, telemetry

app = typer.Typer(no_args_is_help=True, add_completion=False)
console = Console()


def _version_callback(value: bool) -> None:
    if value:
        # Plain print: machine-readable, no Rich number colouring under FORCE_COLOR.
        typer.echo(__version__)
        raise typer.Exit


def _need(extra: str, module: str) -> ModuleType:
    """Import an optional module or exit 3 with the install line for uv and pip."""
    try:
        return importlib.import_module(module)
    except ImportError as exc:
        spec = f"propertybot[{extra}]"
        typer.echo(
            f"This command needs the '{extra}' extra. Install it with:\n"
            f'  uv tool install "{spec}"\n  pip install "{spec}"',
            err=True,
        )
        raise typer.Exit(code=3) from exc


@app.callback()
def main(
    version: bool = typer.Option(
        False,
        "--version",
        callback=_version_callback,
        is_eager=True,
        help="Print the version and exit.",
    ),
) -> None:
    """propertybot command line."""
    telemetry.setup()


@app.command()
def hello(name: str = typer.Argument("world", help="Who to greet.")) -> None:
    """Print a greeting. Example command; replace with real ones."""
    try:
        with telemetry.span("cli.hello", {"surface": "cli", "cli.command": "hello"}):
            message = greet(name)
        console.print(message)
    except ValueError as exc:
        console.print(f"[red]error:[/red] {exc}")
        raise typer.Exit(code=2) from exc


@app.command()
def analyze(
    file: Annotated[Path, typer.Argument(help="JSON file with one listing's numbers.")],
) -> None:
    """Print the rehab estimate and the investment returns for one listing."""
    try:
        with telemetry.span("cli.analyze", {"surface": "cli", "cli.command": "analyze"}):
            result = analyze_property(json.loads(file.read_text()))
        # Plain echo: the output is JSON for other programs, so no Rich coloring.
        typer.echo(json.dumps(result, indent=2))
    except (ValueError, OSError) as exc:
        console.print(f"[red]error:[/red] {exc}")
        raise typer.Exit(code=2) from exc


@app.command("photo-labels")
def photo_labels(
    file: Annotated[Path, typer.Argument(help="JSON file with a list of labeled photos.")],
) -> None:
    """Print a score for each feature of each room from a listing's photo labels."""
    try:
        with telemetry.span("cli.photo_labels", {"surface": "cli", "cli.command": "photo-labels"}):
            result = score_photo_labels(json.loads(file.read_text()))
        # Plain echo: the output is JSON for other programs, so no Rich coloring.
        typer.echo(json.dumps(result, indent=2))
    except (ValueError, OSError) as exc:
        console.print(f"[red]error:[/red] {exc}")
        raise typer.Exit(code=2) from exc


@app.command()
def serve(
    host: str = typer.Option("127.0.0.1", help="Interface to bind. Loopback by default."),
    port: int = typer.Option(8000, help="Port to listen on."),
) -> None:
    """Run the HTTP adapter with uvicorn (needs the api extra)."""
    uvicorn = _need("api", "uvicorn")
    rest = _need("api", "propertybot.rest.app")
    uvicorn.run(rest.create_app(), host=host, port=port)


@app.command()
def mcp() -> None:
    """Run the MCP server over stdio (needs the mcp extra)."""
    server = _need("mcp", "propertybot.mcp_server.server")
    server.build_server().run("stdio")


@app.command()
def tui(
    light: bool = typer.Option(False, "--light", help="Start in the light theme."),
) -> None:
    """Open the terminal UI (needs the tui extra)."""
    screen = _need("tui", "propertybot.tui.app")
    screen.build_app(light=light).run()


if __name__ == "__main__":
    app()
