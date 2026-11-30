<p align="center">
  <img src="docs/assets/banner.svg" alt="propertybot: one tested Python library, with a CLI, an HTTP API, an MCP server and a terminal UI on top" width="100%">
</p>

PropertyBot estimates what a listed home costs to repair from its size and condition, then computes the return of buying it with cash, with a loan, as a BRRRR deal or as a flip.

[![CI](https://github.com/espin086/propertybot/actions/workflows/ci.yml/badge.svg)](https://github.com/espin086/propertybot/actions/workflows/ci.yml)
[![Coverage](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fespin086%2Fpropertybot%2Fbadges%2Fcoverage.json)](https://github.com/espin086/propertybot/actions/workflows/ci.yml)
[![CodeQL](https://github.com/espin086/propertybot/actions/workflows/codeql.yml/badge.svg)](https://github.com/espin086/propertybot/actions/workflows/codeql.yml)
[![License](https://img.shields.io/github/license/espin086/propertybot)](https://github.com/espin086/propertybot/blob/main/LICENSE)

```bash
git clone https://github.com/espin086/propertybot && cd propertybot
uv sync --locked --all-extras                   # environment from the lock file
uv run propertybot analyze examples/listing.json
```

**Built with**
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![uv](https://img.shields.io/badge/uv-DE5FE9?logo=uv&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![MCP](https://img.shields.io/badge/MCP-000000?logo=modelcontextprotocol&logoColor=white)
![Typer](https://img.shields.io/badge/Typer-000000?logo=typer&logoColor=white)
![Textual](https://img.shields.io/badge/Textual-3F4FD9)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![OpenTelemetry](https://img.shields.io/badge/OpenTelemetry-425CC7?logo=opentelemetry&logoColor=white)
![Ruff](https://img.shields.io/badge/Ruff-D7FF64?logo=ruff&logoColor=black)
![pre-commit](https://img.shields.io/badge/pre--commit-FAB040?logo=pre-commit&logoColor=black)
![OpenSpec](https://img.shields.io/badge/OpenSpec-444444)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?logo=githubactions&logoColor=white)

## The problem

A rental investor reading listings has two questions the listing does not answer: what will
this house cost to fix, and what does it return after that. Answering them by hand means a
walkthrough, a contractor quote and a spreadsheet for every house, so most listings never
get looked at.

PropertyBot was a product I led in 2021 and 2022 that answered both questions for every new
listing in a city, every day, without a person in the loop. It read the listing photos to
judge the condition of the home, turned the condition into a list of repairs, priced the
repairs, and ran the purchase through four buying strategies.

This repository is the analysis from that product, rebuilt as one tested Python library.
The original AWS pipeline is kept under [`reference/`](reference/README.md) so the whole
system can be read, but nothing here is deployed.

## How the 2022 system worked

![Data collection: scheduled Lambdas pull listings, details and photos](reference/diagrams/pb-data-collection.png)

1. **Collect.** A schedule started Lambdas that pulled new listings, listing details and
   photos for each city from a real estate listings API and stored them in S3 and DynamoDB.
2. **Read the photos.** Custom Amazon Rekognition models first named the room in each photo,
   then a model for that room type tagged what it saw: `kitchen-cabinets-old`,
   `bathroom-sink-new`. A text model read the listing description for phrases such as
   "new roof".
3. **Score the condition.** The tags were summed by room and feature, and each home was
   given one of three conditions: modern or remodeled, old or dated, destroyed.
4. **Price the rehab.** The condition chose a list of repairs. Each repair was priced as
   quantity times labor plus material, with quantities derived from the home's size and
   bathroom count and unit prices kept per city.
5. **Compute the returns.** The rehab cost, the price, a rent estimate and an after-repair
   value went into a calculator for cash purchase, leverage, BRRRR and fix and flip.

![Data processing: labeling queues, aggregation and the final calculations](reference/diagrams/pb-data-processing.png)

## What runs today

Steps 3 to 5 are the library in `src/propertybot/core/`. They are pure functions with no
network calls, tested against the worked examples in the original calculator
documentation, so the numbers match what the deployed service returned in 2022.

```bash
uv run propertybot analyze examples/listing.json
```

For the made-up listing in `examples/` (60,000 dollars, 1,000 square feet, one bathroom,
dated, rent 1,100 a month, worth 110,000 repaired) it reports:

| | Result |
|---|---|
| Rehab cost | 16,740 from 8 priced repairs; 3 more repairs are named as unpriced |
| Cash purchase | 943.90 a month before vacancy and maintenance, 16.3% cash-on-cash after them |
| Leverage (75% loan) | 18,000 down, 613.84 a month net, 40.9% cash-on-cash |
| BRRRR | all-in 80,340, refinance loan 82,500, so no cash is left in the deal |
| Fix and flip | 29,660 profit, a 36.9% return |

Photo tags are scored with a second command:

```bash
uv run propertybot photo-labels examples/photos.json
```

```json
{"kitchen": {"cabinets": -140.0, "floor": 90.0}, "bathroom": {"sink": 75.5}}
```

A negative score means the feature looked worn across that room's photos.

The inputs, every output field and the assumptions are in
[docs/CALCULATORS.md](docs/CALCULATORS.md).

## Every surface calls the same functions

| Surface | Command |
|---|---|
| Library | `uv run python -c "import json, propertybot as p; print(p.analyze_property(json.load(open('examples/listing.json')))['rehab']['total_cost'])"` |
| CLI | `uv run propertybot analyze examples/listing.json` |
| HTTP API | `uv run propertybot serve`, then `curl -s -X POST http://127.0.0.1:8000/analyze -H 'content-type: application/json' -d @examples/listing.json` |
| MCP server | `uv run propertybot mcp` exposes `analyze_property` and `score_photo_labels` as tools ([setup](docs/MCP.md)) |
| Terminal UI | `uv run propertybot tui`, type a file path in the Property card |
| Quality gate | `make check`: lint, types, tests with a coverage floor, OpenSpec validation |

## What is not here

- **The rent estimate and the after-repair value.** In 2022 they came from a rental
  estimate API and a table of sale prices by ZIP code. Here they are inputs.
- **The full price table.** Unit prices lived in a database that is not in any repository.
  Twelve Cleveland prices survive in the original documentation and ship as the sample
  table. The other eleven repairs are reported as unpriced until you pass your own prices.
- **The trained image models and the listing data.** The models lived in an AWS account
  and the listings belong to the listings provider. Neither is in this repository.
- **The web client, user accounts and payments.** They were not part of the analysis.

## What I would change

The port reproduces the 2022 numbers on purpose, so these behaviors are still in the code
and are listed in [docs/CALCULATORS.md](docs/CALCULATORS.md):

- The management fee percentage is added to yearly expenses as a dollar amount, so a 10%
  fee costs 10 dollars a year where it should cost 10% of the rent.
- The cash purchase uses a flat 1,500 closing cost and ignores the closing cost percentage.
- The default utilities figure is a monthly amount used as a yearly one.
- The condition is one label for the whole home. The room scores are computed but never
  feed the repair list, so a home with a new kitchen and a ruined bathroom is priced the
  same as the reverse.

## Credits

PropertyBot was built by a small team. From the commit history of the original
repositories: Pietro Sette wrote most of the deployed pipeline and the API, Divyessh
Maheshwari wrote the three calculator services, and two more contributors (GitHub
`atmankakadiya` and `krushik08`) wrote the first web client and API. I led the product and
wrote the data ingestion, the model training notebooks and the early calculators.

## Install

The adapters are optional extras: `api` for `serve`, `mcp` for the MCP server, `tui` for the
terminal UI, `all` for all three. Without an extra the command exits 3 and prints the
install line. Nothing has been released yet, so only the first four rows work today.

| Path | Command | Works |
|---|---|---|
| uv tool, from GitHub | `uv tool install "propertybot[all] @ git+https://github.com/espin086/propertybot"` | now |
| uvx, no install | `uvx --from "propertybot[mcp] @ git+https://github.com/espin086/propertybot" propertybot mcp` | now |
| pip, from GitHub | `pip install "propertybot[all] @ git+https://github.com/espin086/propertybot"` | now |
| Docker, built locally | `docker build -t propertybot . && docker run --rm propertybot --version` | now |
| uv tool or pip, from a package index | `uv tool install "propertybot[all]"` | after a first release |
| Homebrew | `brew install espin086/tap/propertybot` | after a release with `BREW_TAP` set |
| Docker, from a registry | `docker run --rm espin086/propertybot --version` | after a release with registry secrets set |

## Read next

- [Calculators](docs/CALCULATORS.md) inputs, outputs and known behaviors
- [Reference code](reference/README.md) the 2022 pipeline, calculators, models and diagrams
- [QUICKSTART](QUICKSTART.md) and [Runbooks](docs/runbooks/README.md) from the project template
- [CHANGELOG](CHANGELOG.md), [CONTRIBUTING](CONTRIBUTING.md) and [SECURITY](SECURITY.md)
- [Observability](docs/OBSERVABILITY.md), [Terminal UI](docs/TUI.md), [Releasing](docs/RELEASING.md)

## How work flows

This repository follows [espin086/project-template](https://github.com/espin086/project-template):
a change starts as an OpenSpec change folder, `core/` stays pure, adapters hold no logic,
and `make check` is the gate for every pull request. The rules are in `AGENTS.md` and
`CONTRIBUTING.md`.
