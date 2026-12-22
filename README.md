# Order Fulfillment: As-Is Process Map

Business Analyst internship, Task 01. A **simulated** practice case; all data is synthetic and fictional.

**Deliverables:** [As-is map](output/as-is-map.md) · [Validation results](output/validation-results.csv) · [Test evidence](output/evidence/) · [Data issues](output/data-issues.csv)

## Workflow
`data/practice-data.csv` (original, never edited) → `src/process_map.py` (check and summarise) → `output/as-is-map.md`, `output/data-issues.csv`
`src/validate.py` runs three test cases and writes `output/validation-results.csv` and `output/evidence/`.

## Run it
Python 3.8+, no extra packages.

    python src/process_map.py
    python src/validate.py

## Input
160 records, 5 fields (see `data/data-dictionary.csv`): order_id (text), stage, elapsed_hours (hours), owner, exception.
Observed values: stages received, processing, shipped, complete; owners Team A, B, C; exceptions none, delayed, missing detail.

## Assumptions
- Stage order: received → processing → shipped → complete. The data has one row per order and no timestamps, so this order is assumed.
- Each arrow on the map is a handoff between consecutive stages. Owners vary within every stage, so the receiving team cannot be named.
- `none` means no exception. A blank value would be treated as missing.
- `elapsed_hours` must be a number of 0 or more.

## Decisions
- The input file is not edited. Problems are listed in `output/data-issues.csv` (the practice file has none).
- Missing values are not filled in. Invalid hours are left out of averages only.
- Median hours are shown beside the mean, because the median is less affected by a few long orders.
- The map is written in Mermaid so it displays directly on GitHub.

## Validation
| Test | Case | Expected | Result |
|---|---|---|---|
| T01 | Normal row | no issues | PASS |
| T02 | Empty elapsed_hours | "missing elapsed_hours" | PASS |
| T03 | elapsed_hours = -4 | "must be a number >= 0" | PASS |

Inputs for the tests are in `data/test-cases/` (synthetic). Logs are in `output/evidence/`.

## Limitations
- One snapshot per order: the actual route, rework loops and handoff times cannot be confirmed.
- It is not stated whether elapsed_hours is time in the current stage or since the order was placed.
- Exception rates describe this sample only and do not show causes.
- The tests cover the data checks, not the correctness of the assumed stage order.
