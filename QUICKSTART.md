# Quickstart

From a clone to a running analysis, in minutes. Each stage ends with one command that proves
it worked, and the output you should see.

## Stage 1: Create

Clone the repository and build its environment. You need Python 3.11 or newer and
[uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/espin086/propertybot
cd propertybot
uv sync --locked --all-extras
uv run propertybot --version
```

Expected output:

```text
0.2.0
```

## Stage 2: Run locally

Analyze the made-up listing that ships with the repository and print its rehab cost:

```bash
uv run propertybot analyze examples/listing.json | uv run python -c 'import json, sys; print(json.load(sys.stdin)["rehab"]["total_cost"])'
```

Expected output:

```text
16740.0
```

The full answer, without the filter, is the rehab line items and the returns for four ways of
buying the home. The fields are explained in [docs/CALCULATORS.md](docs/CALCULATORS.md).

Then start the HTTP adapter and ask it for its health:

```bash
uv run propertybot serve --port 8000
curl -s http://127.0.0.1:8000/healthz
```

Expected output of `curl`:

```text
{"status":"ok"}
```

Then open the terminal UI. It needs an interactive terminal:

```bash
uv run propertybot tui
```

Type `JJ` and press Enter. Expected in the Result card:

```text
Hello, JJ.
```

Ctrl+T switches between the dark and light theme, F1 lists the keys and Ctrl+Q quits. The colors
and the practices behind the screen are in [docs/TUI.md](docs/TUI.md).

## Stage 3: See a trace

Needs Docker for the local Grafana stack, and the `otel` extra (already installed by the
`--all-extras` of stage 1). The full explanation is in [docs/OBSERVABILITY.md](docs/OBSERVABILITY.md).

```bash
docker compose --profile observability up -d lgtm
OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4318 uv run propertybot serve --port 8000
curl -s http://127.0.0.1:8000/healthz
```

Expected output of `curl`:

```text
{"status":"ok"}
```

Then open <http://127.0.0.1:3000>, go to Explore, choose the Tempo data source and find the span
`http.GET /healthz` for service `propertybot`.
