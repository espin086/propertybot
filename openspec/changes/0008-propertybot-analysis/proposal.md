---
change: 0008-propertybot-analysis
milestone: v0.3.0
depends_on: [0005-one-template-every-surface, 0007-terminal-ui]
status: implemented
issue: https://github.com/espin086/propertybot/issues/1
---

# 0008: The PropertyBot analysis in one tested library

Closes #1. The maintainer asked for this change and its implementation in one session, so the
plan and the code land in one pull request (`.claude/rules/one-pr-per-spec.md`). This is an
exception to the plan-first sequence in `CONTRIBUTING.md`, stated here so a reviewer can refuse it.

## Outcome

```
uv run propertybot analyze examples/listing.json        # rehab cost and returns
uv run propertybot photo-labels examples/photos.json    # per-room feature scores
```

The same two functions answer over HTTP, MCP and the terminal UI. The 2022 system they
came from can be read under `reference/`.

## Why

PropertyBot was a real estate analysis product built in 2021 and 2022. Its code is in seven
private repositories that overlap, carry keys in their history and vendor about 2,500
library files. Nothing in them can be shown or reused, and the calculations only ran inside
AWS Lambdas that called live services, so they had no tests. This change moves the analysis
into one library where it runs offline and is tested against the numbers the deployed
service documented.

## What changes

- `core/mortgage.py`, `core/returns.py`, `core/rehab.py`, `core/prices.py`,
  `core/photos.py`, `core/analysis.py`: pure functions ported from the 2022 Lambdas.
- Two public callables, `analyze_property` and `score_photo_labels`, on every surface.
- `reference/`: the original pipeline, calculators, models, remodel API code and diagrams.
- `examples/`, `docs/CALCULATORS.md` and a README that explains the system.

## Sources

| Part | Taken from | Lands in |
|---|---|---|
| Investment calculator | `propertybot-data-engineering/lambdas/investmentCalculator.py` | `core/returns.py`, `core/mortgage.py` |
| Construction cost | `.../lambdas/constructionCost.py` | `core/rehab.py`, `core/prices.py` |
| Repairs by condition, defaults | `.../lambdas/ROICalculator.py` | `core/rehab.py`, `core/analysis.py` |
| Label aggregation | `propertybot-data-pipeline/aggregate_labels.py` | `core/photos.py` |
| Fifty percent rule | `.../old_calculators/fifty_percent_rule.py` | `core/mortgage.py` |
| Everything else listed in `reference/README.md` | the three repositories above and `propertybot-server` | `reference/`, unported |

## Decisions

1. **Reproduce the 2022 numbers, quirks included.** The only known answers are the worked
   examples in the original documentation. Fixing a behavior would leave that part with no
   independent expected value. The behaviors are listed in `docs/CALCULATORS.md` and the
   README, and can be fixed one at a time in later changes, each with its own test.
2. **Live lookups become inputs.** Rent, after-repair value and the listing itself came from
   services that no longer run. The library takes them as arguments.
3. **Ship only recovered prices.** The price table was in a database. Twelve prices survive
   in the documentation; the other eleven repairs are reported as unpriced, not guessed.
4. **The TypeScript remodel model is reference only.** It has no documented examples to test
   a port against. It stays under `reference/remodel-api/`.
5. **The template's `greet` example stays for now.** It is wired into the template's CI
   quickstart job, tracing tests and synced docs. Removing it is a separate change.
6. **Fresh history, edited copy.** No history is imported. The reference files are edited to
   remove account numbers, endpoints and two hard-coded keys, and a test keeps them out.

## Out of scope

Redeploying to AWS, the web clients, accounts and payments, making the repository public,
and porting `remodel.ts`.
