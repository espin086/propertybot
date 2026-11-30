"""FastAPI adapter. Import creates no app and opens no socket; call ``create_app()``."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from propertybot import __version__, analyze_property, greet, score_photo_labels, telemetry


class HelloRequest(BaseModel):
    """Body of ``POST /hello``."""

    name: str = "world"


class HelloResponse(BaseModel):
    """Reply of ``POST /hello``."""

    message: str


def _bad_input(_request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": str(exc)})


def _unexpected(_request: Request, _exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=500, content={"detail": "internal error"})


def create_app() -> FastAPI:
    """Build the application. A factory, so tests need no server."""
    app = FastAPI(title="propertybot", version=__version__)
    app.add_exception_handler(ValueError, _bad_input)
    app.add_exception_handler(Exception, _unexpected)

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        """Liveness probe."""
        return {"status": "ok"}

    @app.get("/version")
    def version() -> dict[str, str]:
        """Return the package version."""
        return {"version": __version__}

    @app.post("/hello")
    def hello(body: HelloRequest) -> HelloResponse:
        """Greet by name."""
        return HelloResponse(message=greet(body.name))

    @app.post("/analyze")
    def analyze(listing: dict[str, Any]) -> dict[str, Any]:
        """Return the rehab estimate and the investment returns for one listing."""
        return analyze_property(listing)

    @app.post("/photo-labels")
    def photo_labels(photos: list[dict[str, Any]]) -> dict[str, dict[str, float]]:
        """Return a score for each feature of each room from a listing's photo labels."""
        return score_photo_labels(photos)

    telemetry.instrument_app(app)
    return app
