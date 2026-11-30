# reference-code: spec delta (0008)

## ADDED Requirements

### Requirement: The 2022 code is kept as reference and is safe to publish

The repository SHALL keep the original pipeline, calculators, models and diagrams under
`reference/`, unimported by the library, with nothing that grants access or identifies a
person.

#### Scenario: The reference copy carries no secrets or live endpoints
- **WHEN** every text file under `reference/` is scanned
- **THEN** no AWS account number, API Gateway host, database host or API key SHALL be found

#### Scenario: Reference notebooks carry no downloaded data
- **WHEN** a notebook under `reference/` is opened
- **THEN** no cell SHALL have saved output

#### Scenario: Code that collects personal contact details is not copied
- **WHEN** `reference/` is listed
- **THEN** the agent contact collector SHALL not be present
