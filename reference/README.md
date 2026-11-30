# Reference: the 2022 PropertyBot code

This folder is the original system, kept so the whole design can be read. None of it runs
from this repository and none of it is imported by the library in `src/`. The tested port of
the analysis is in `src/propertybot/core/`.

| Folder | What it holds | Came from |
|---|---|---|
| `pipeline/` | The deployed serverless jobs: listing collection, photo labeling, label aggregation, sold tracking, model start and stop, `serverless.yml` and the deploy workflow. `SCHEDULE-AND-DATA-SOURCES.md` documents the daily schedule and the listings API | `propertybot-data-pipeline`, README from `propertybot-data-engineering` |
| `calculators/` | The ROI, investment and construction cost Lambdas, the three documents with their worked examples, and the final-calculations notebook | `propertybot-data-engineering/lambdas` |
| `models/` | Listing description NLP and the notebooks that built the room classifier and prepared text for Amazon Comprehend | `propertybot-data-engineering/data_engineering` |
| `remodel-api/` | The TypeScript remodel cost model and photo labeling helpers the 2022 API served, with their database models | `propertybot-server` |
| `early-calculators/` | The first rule-of-thumb calculators: fifty percent rule, mortgage payment, rental income, property filter | `propertybot-data-engineering/old_calculators` |
| `diagrams/` | Architecture and sequence diagrams | `propertybot-data-engineering` |

## What was changed in the copy

The files are as written in 2021 and 2022 except for these edits, made so the folder is safe
to publish. `tests/test_reference.py` fails if any of them comes back.

- The AWS account number in queue, topic, role and model names is replaced with zeros.
- API Gateway and database host names are replaced with placeholders.
- Two keys that were hard-coded in a notebook and in a commented-out line are replaced with
  placeholders. Every other key was already read from the environment.
- Notebook outputs and kernel metadata are cleared, so no downloaded listing data is here.
- Three debug messages with profanity are reworded.

## What was left out

- About 2,500 vendored library files that the Lambda packages carried.
- The script and notebook that collected real estate agents' contact details.
- Downloaded listings, photos and the trained image models.
- The web clients, user accounts and Stripe payment code.

## What is not ported

`remodel-api/remodel.ts` is a second, later cost model (782 lines) that priced a remodel
room by room. The library ports the Python calculators, which have documented worked
examples to test against. Porting the TypeScript model is open work.
