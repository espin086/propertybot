# investment-analysis: spec delta (0008)

## ADDED Requirements

### Requirement: Returns match the 2022 investment calculator

`investment_returns` SHALL return cash purchase, leverage, BRRRR and fix and flip results
that equal the worked example in the original calculator documentation.

#### Scenario: The documented cash purchase example is reproduced
- **WHEN** the documented inputs are given (price 24,750, rent 950, after-repair value 65,000)
- **THEN** the cash purchase monthly gross income SHALL be 715.25
- **AND** the cash-on-cash return SHALL be 28.354285714285716 percent

#### Scenario: The documented leverage example is reproduced
- **WHEN** the documented inputs are given with a loan of 19,800
- **THEN** the down payment SHALL be 7,950
- **AND** the monthly principal and interest SHALL be 96.82540039527737

#### Scenario: The documented BRRRR example is reproduced
- **WHEN** the documented inputs are given with a rehab cost of 30,765
- **THEN** the cash left in the deal SHALL be 8,250
- **AND** the gross cash-on-cash return SHALL be 69.3606004094048 percent

#### Scenario: The documented fix and flip example is reproduced
- **WHEN** the documented inputs are given
- **THEN** the profit SHALL be 8,000

#### Scenario: No cash left in the deal reports no percentage
- **WHEN** the refinance loan exceeds purchase, closing and rehab
- **THEN** both BRRRR cash-on-cash fields SHALL be null

#### Scenario: An incomplete request is an error
- **WHEN** an input is missing or is not a number
- **THEN** a `ValueError` SHALL name the problem and no result SHALL be returned

### Requirement: Rehab cost follows the home's condition

`rehab_estimate` SHALL choose repairs from the condition, take quantities from the size and
bathroom count, and price each repair as units times labor plus material.

#### Scenario: The documented rehab example totals 51,380.25
- **WHEN** the dimensions and repairs of the documented example are priced with the sample table
- **THEN** the total SHALL be 51,380.25 and each line cost SHALL equal the documented one

#### Scenario: A repair without a price is named and adds nothing
- **WHEN** a repair has no row in the price table
- **THEN** it SHALL appear under `unpriced` and add nothing to the total

#### Scenario: The condition chooses the repairs
- **WHEN** the condition is modern, dated, destroyed or unknown
- **THEN** the repairs SHALL be none, the 10 dated repairs, the 19 destroyed repairs, or the dated repairs

#### Scenario: A description tag moves the forced air system
- **WHEN** a tag says the air system is new or old
- **THEN** the forced air repair SHALL be removed or added

### Requirement: Photo labels become room scores

`score_photo_labels` SHALL sum each label's signed confidence by room and feature.

#### Scenario: Scores add up across the photos of a room
- **WHEN** two kitchen photos carry `kitchen-cabinets-old` at 80 and `kitchen-cabinets-ugly` at 60
- **THEN** the kitchen cabinets score SHALL be -140

### Requirement: One listing gives rehab and returns on every surface

`analyze_property` and `score_photo_labels` SHALL be public and reachable from the CLI, the
HTTP API, the MCP server and the terminal UI, each returning the library's answer.

#### Scenario: The rehab total feeds the returns
- **WHEN** a dated 1,000 square foot, one bathroom listing is analyzed
- **THEN** the rehab total SHALL be 16,740 and the BRRRR all-in cost SHALL include it

#### Scenario: The command line analyzes a listing file
- **WHEN** `propertybot analyze examples/listing.json` runs
- **THEN** it SHALL print the JSON that `analyze_property` returns and exit 0

#### Scenario: The command line scores a photo label file
- **WHEN** `propertybot photo-labels examples/photos.json` runs
- **THEN** it SHALL print the JSON that `score_photo_labels` returns and exit 0

#### Scenario: A missing, malformed or incomplete file exits 2 with the reason
- **WHEN** the file is absent, is not JSON or lacks a required input
- **THEN** the command SHALL exit 2 and print the reason

#### Scenario: POST /analyze returns the library's answer
- **WHEN** a listing is posted to `/analyze`
- **THEN** the response SHALL be 200 with the library's answer, or 422 for a bad listing

#### Scenario: POST /photo-labels returns the library's answer
- **WHEN** a list of photos is posted to `/photo-labels`
- **THEN** the response SHALL be 200 with the library's answer

#### Scenario: The MCP tool returns the library's answer
- **WHEN** a client calls `analyze_property`
- **THEN** the tool SHALL return the library's answer, and a bad listing SHALL be a tool error

#### Scenario: The MCP photo tool returns the library's answer
- **WHEN** a client calls `score_photo_labels`
- **THEN** the tool SHALL return the library's answer

#### Scenario: The terminal UI analyzes a listing file
- **WHEN** a user enters a listing file path and presses Analyze listing
- **THEN** the result card SHALL show the library's answer in the success state

#### Scenario: Photo scores show in the result card; a missing file is an error state
- **WHEN** a user presses Score photos, then analyzes a path that does not exist
- **THEN** the scores SHALL show, and the missing file SHALL show as an error without a crash
