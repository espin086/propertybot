<p align="center">
  <img src="docs/assets/banner.svg" alt="propertybot: repair cost and rental returns for a listed home" width="100%">
</p>

**Tells a rental investor what a listed home will cost to repair and what it returns as a cash purchase, loan, BRRRR deal or flip, given a rent and resale estimate.**

[![CI](https://github.com/espin086/propertybot/actions/workflows/ci.yml/badge.svg)](https://github.com/espin086/propertybot/actions/workflows/ci.yml)
[![Coverage](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fespin086%2Fpropertybot%2Fbadges%2Fcoverage.json)](https://github.com/espin086/propertybot/actions/workflows/ci.yml)
[![CodeQL](https://github.com/espin086/propertybot/actions/workflows/codeql.yml/badge.svg)](https://github.com/espin086/propertybot/actions/workflows/codeql.yml)
[![License](https://img.shields.io/github/license/espin086/propertybot)](https://github.com/espin086/propertybot/blob/main/LICENSE)

## Why it matters

A rental investor reading listings has two questions the listing does not answer: what will this
house cost to fix, and what does it return after that. Answering them by hand takes a walkthrough,
a contractor quote and a spreadsheet for every house, so many listings never get looked at.
PropertyBot answers both in one command from the listing's size, condition and price plus your
rent and resale-value estimates, so an investor can check each listing in seconds and visit only
the ones whose numbers work.

## What you can do with it

| You want to | PropertyBot gives you |
|---|---|
| Know what a house will cost to fix | A priced repair list built from the home's size, bathroom count and condition, plus the repairs it could not price |
| Compare buying strategies on one house | Returns for a cash purchase, a loan, a BRRRR deal and a fix and flip, side by side |
| Score the condition shown in listing photos | Per-room feature scores from the photo tags you supply, where a negative score means the feature looked worn |
| Plug the numbers into your own tools | One library offered four ways: a command line, an HTTP API, an MCP server that AI assistants can call, and a terminal app |
| Trust the math | Calculators ported from the 2022 product and tested against its documented worked examples, with the known quirks listed under Status and roadmap |

## See it in action

For the made-up listing in `examples/` (60,000 dollars, 1,000 square feet, one bathroom, dated, rent
1,100 a month, worth 110,000 repaired), `propertybot analyze examples/listing.json` reports:

| | Result |
|---|---|
| Rehab cost | 16,740 from 8 priced repairs; 3 more repairs are named as unpriced |
| Cash purchase | 943.90 a month before vacancy and maintenance, 16.3% cash-on-cash after them |
| Leverage (75% loan) | 18,000 down, 613.84 a month net, 40.9% cash-on-cash |
| BRRRR | all-in 80,340, refinance loan 82,500, so the refinance returns 2,160 more than the deal cost |
| Fix and flip | 29,660 profit, a 36.9% return |

`propertybot photo-labels examples/photos.json` scores photo tags by room:

```json
{"kitchen": {"cabinets": -140.0, "floor": 90.0}, "bathroom": {"sink": 75.5}}
```

The terminal app over the same functions:

![The terminal UI in the dark theme](docs/assets/tui-dark.svg)

## Get started

```bash
git clone https://github.com/espin086/propertybot && cd propertybot
uv sync --locked --all-extras                   # environment from the lock file
uv run propertybot analyze examples/listing.json
uv run propertybot photo-labels examples/photos.json
```

The inputs, every output field and the assumptions are in [docs/CALCULATORS.md](docs/CALCULATORS.md).
[QUICKSTART](QUICKSTART.md) walks from a new copy to a running app.

## How it works

The logic lives in one library of pure functions in `src/propertybot/core/`, with no network calls.
The condition of the home chooses a list of repairs, each priced as quantity times labor plus
material from a per-city price table. The rehab cost, the price, a rent estimate and an after-repair
value then go through the cash, loan, BRRRR and flip calculators. The command line, the HTTP API,
the MCP server and the terminal app are thin adapters over that library.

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

## Status and roadmap

In development. The analysis library, command line, HTTP API, MCP server and terminal app run today
from a checkout, but nothing is deployed and nothing has been released yet, so installs come from
GitHub. The original 2022 AWS pipeline is kept under [`reference/`](reference/README.md) so the whole
system can be read.

Not in this repository:

- **The rent estimate and the after-repair value.** In 2022 they came from a rental estimate API and
  a table of sale prices by ZIP code. Here they are inputs.
- **The full price table.** Unit prices lived in a database that is not in any repository. Twelve
  Cleveland prices survive in the original documentation and ship as the sample table. The other
  eleven repairs are reported as unpriced until you pass your own prices.
- **The photo and listing-text models and the listing data.** In 2022 custom Amazon Rekognition
  models tagged the photos and a text model read the listing description. They lived in an AWS
  account and the listings belong to the listings provider, so neither is here. The library scores
  tags you supply.
- **The web client, user accounts and payments.** They were not part of the analysis.

Known behaviors the port keeps on purpose, so its numbers match the 2022 service. They are listed in
[docs/CALCULATORS.md](docs/CALCULATORS.md) and are candidates for fixes:

- The management fee percentage is added to yearly expenses as a dollar amount, so a 10% fee costs
  10 dollars a year where it should cost 10% of the rent.
- The cash purchase uses a flat 1,500 closing cost and ignores the closing cost percentage.
- The default utilities figure is a monthly amount used as a yearly one.
- The condition is one label for the whole home. The room scores are computed but never feed the
  repair list, so a home with a new kitchen and a ruined bathroom is priced the same as the reverse.
- A listing with no size uses a default of 1,658 square feet in code, while the documentation says
  1,678. The code value is used.

Next: nothing is planned beyond the open issue that rewrote this README
([#8](https://github.com/espin086/propertybot/issues/8)); the unreleased version is waiting on a
first release (see [Releasing](docs/RELEASING.md)).

## For developers

### Every surface, with a command that proves it

| Surface | Command |
|---|---|
| Library | `uv run python -c "import json, propertybot as p; print(p.analyze_property(json.load(open('examples/listing.json')))['rehab']['total_cost'])"` |
| CLI | `uv run propertybot analyze examples/listing.json` |
| HTTP API | `uv run propertybot serve`, then `curl -s -X POST http://127.0.0.1:8000/analyze -H 'content-type: application/json' -d @examples/listing.json` |
| MCP server | `uv run propertybot mcp` exposes `analyze_property` and `score_photo_labels` as tools ([setup](docs/MCP.md)) |
| Terminal UI | `uv run propertybot tui`, type a file path in the Property card |
| Quality gate | `make check`: lint, types, tests with a coverage floor, OpenSpec validation |

### How the 2022 system worked

PropertyBot was a product JJ Espinoza led in 2021 and 2022 that answered both questions for every new
listing in a city, every day, without a person in the loop. This repository is the analysis from that
product, rebuilt as one tested Python library. Nothing from the AWS pipeline is deployed.

![Data collection: scheduled Lambdas pull listings, details and photos](reference/diagrams/pb-data-collection.png)

1. **Collect.** A schedule started Lambdas that pulled new listings, listing details and photos for
   each city from a real estate listings API and stored them in S3 and DynamoDB.
2. **Read the photos.** Custom Amazon Rekognition models first named the room in each photo, then a
   model for that room type tagged what it saw: `kitchen-cabinets-old`, `bathroom-sink-new`. A text
   model read the listing description for phrases such as "new roof".
3. **Score the condition.** The tags were summed by room and feature, and each home was given one of
   three conditions: modern or remodeled, old or dated, destroyed.
4. **Price the rehab.** The condition chose a list of repairs. Each repair was priced as quantity
   times labor plus material, with quantities derived from the home's size and bathroom count and
   unit prices kept per city.
5. **Compute the returns.** The rehab cost, the price, a rent estimate and an after-repair value went
   into a calculator for cash purchase, leverage, BRRRR and fix and flip.

![Data processing: labeling queues, aggregation and the final calculations](reference/diagrams/pb-data-processing.png)

Steps 3 to 5 are the library in `src/propertybot/core/` today. They are tested against the worked
examples in the original calculator documentation, so the numbers match what the deployed service
returned in 2022.

### Install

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

### How work flows

This repository follows [espin086/project-template](https://github.com/espin086/project-template):
a change starts as an OpenSpec change folder, `core/` stays pure, adapters hold no logic,
and `make check` is the gate for every pull request. The rules are in `AGENTS.md` and
`CONTRIBUTING.md`.

### Read next

- [Calculators](docs/CALCULATORS.md) inputs, outputs and known behaviors
- [Reference code](reference/README.md) the 2022 pipeline, calculators, models and diagrams
- [QUICKSTART](QUICKSTART.md) and [Runbooks](docs/runbooks/README.md) from the project template
- [CHANGELOG](CHANGELOG.md), [CONTRIBUTING](CONTRIBUTING.md) and [SECURITY](SECURITY.md)
- [Observability](docs/OBSERVABILITY.md), [Terminal UI](docs/TUI.md), [Releasing](docs/RELEASING.md)

### Credits

PropertyBot was built by a small team. From the commit history of the original repositories: Pietro
Sette wrote most of the deployed pipeline and the API, Divyessh Maheshwari wrote the three calculator
services, and two more contributors (GitHub `atmankakadiya` and `krushik08`) wrote the first web
client and API. JJ Espinoza led the product and wrote the data ingestion, the model training
notebooks and the early calculators.

## License

[MIT](LICENSE)
