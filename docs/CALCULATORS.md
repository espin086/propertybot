# Calculators

What goes in, what comes out, and where the port keeps a 2022 behavior that I would change.
The code is in `src/propertybot/core/`; the original services are in `reference/calculators/`.

## `analyze_property(listing)`

One listing in, a rehab estimate and the returns out. Also `propertybot analyze FILE`,
`POST /analyze`, the MCP tool `analyze_property` and the Property card of the terminal UI.

| Input | Required | Default | Meaning |
|---|---|---|---|
| `purchase_price` | yes | | Price paid, dollars |
| `monthly_rent` | yes | | Expected rent per month |
| `bathrooms` | yes | | Sets the count of tubs, sinks, toilets and vanities |
| `after_repair_value` | yes | | What the home is worth once repaired |
| `square_feet` | no | 1658 | Sets floor, tile, vinyl, paint and roof quantities |
| `condition` | no | `old/dated` | `modern/remodeled`, `old/dated` or `destroyed/mess` |
| `description_tags` | no | none | Phrases from the listing text such as `new forced air` or `old a/c` |
| `annual_property_taxes`, `annual_insurance` | no | 0 | Dollars per year |
| `annual_water_garbage_lawn` | no | 63.18 | Dollars per year |
| `vacancy_percent`, `maintenance_percent` | no | 5 | Percent of yearly rent |
| `management_fee_percent` | no | 10 | See known behaviors |
| `loan_amount` | no | 75% of price | For the leverage strategy |
| `interest_rate_percent`, `loan_term_months` | no | 4.2, 360 | For both loans |
| `closing_cost_percent` | no | 6 | Percent of price, BRRRR and flip only |

The answer has two parts. `rehab` holds `condition`, `line_items` (category, task, job unit,
labor, material, units, cost), `unpriced` and `total_cost`. `returns` holds `inputs`,
`cash_purchase`, `leverage`, `brrrr` and `fix_and_flip`.

## How the rehab cost is built

1. **Quantities** come from the home: floor, paint and roof from the square feet; tile and
   refinished hardwood at 30% of the floor each, vinyl at 40%; plumbing fixtures from the
   bathroom count; 10 doors, 75 square feet of countertop, 95 of tile shower and 10 linear
   feet of kitchen cabinet for every home.
2. **Repairs** come from the condition. A remodeled home needs none. A dated home gets 10:
   repaint, circuit panel, granite countertops, refinished hardwood, tile, vinyl, bathroom
   sink, tile shower, kitchen sink and toilet. A destroyed home gets 19: everything except
   wood shingles and the three landscaping tasks.
3. **Description tags** adjust one repair: `new` forced air, central air or a/c removes the
   forced air system, `old` adds it.
4. **Price** is units times labor plus material, per repair, from a price table.

The sample price table has the twelve Cleveland prices printed in the 2022 documentation. A
repair with no price adds nothing and is listed under `unpriced`. Pass your own table to
`propertybot.core.rehab.price_repairs` to price the rest.

## How the returns are computed

| Strategy | Cash in | Yearly income before vacancy and maintenance |
|---|---|---|
| Cash purchase | price + 1,500 | rent - fixed costs |
| Leverage | price - loan + 3,000 in fees | rent - fixed costs - loan payments |
| BRRRR | price + closing + rehab - refinance loan at 75% of after-repair value | rent - fixed costs - refinance payments |
| Fix and flip | price + closing + rehab | profit = after-repair value - rehab - price - closing |

Fixed costs are taxes, insurance, utilities and the management fee. Net income subtracts
vacancy and maintenance. When the BRRRR refinance returns more than the cash put in, the
cash-on-cash fields are `null`; the 2022 service printed "INFINITE".

The worked example in `reference/calculators/Investment-Calculator-Docs.md` is the test in
`tests/test_returns.py`, and the one in `Construction-Cost-Docs.md` is the test in
`tests/test_rehab.py`.

## `score_photo_labels(photos)`

Each photo is `{"room": "kitchen", "labels": [{"Name": "kitchen-cabinets-old", "Confidence": 80}]}`.
The room and the quality word are stripped from each label. The confidence is added for
nice, neutral and new, and subtracted for old, ugly and destroyed. The answer is
`{room: {feature: score}}`. Photos with no room are skipped.

## Known behaviors kept from 2022

The port reproduces the deployed service so its documented outputs can be the tests. These
are the places I would change in a next version.

| Behavior | Effect |
|---|---|
| The management fee percentage is added to yearly fixed costs as dollars | A 10% fee counts as 10 dollars a year. `inputs.annual_management_fee` shows the real figure but no strategy uses it |
| Cash purchase closing cost is a flat 1,500 | `closing_cost_percent` only affects BRRRR and fix and flip |
| The utilities default, 63.18, was a monthly figure | It is used as a yearly cost |
| The ROI service passed monthly taxes and insurance into yearly fields | Here the inputs are named `annual_` and the caller supplies yearly amounts, so this one is not reproduced |
| The condition is one label for the whole home | Room scores from the photos do not change the repair list |
| The missing-size default is 1,658 square feet in code and 1,678 in the documentation | The code value is used |
