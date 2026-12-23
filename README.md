# Superstore Retail Sales — Power BI Analytics

An end-to-end Power BI analytics project based on the supplied U.S. retail Superstore workbook. The project is being built around verified source data, a documented semantic model, reviewed DAX definitions, and an executive dashboard with tested Power BI interactions.

> **Current release status: PARTIAL — PBIX RELEASE GATE NOT PASSED.** The repository has been bootstrapped and the source workbook has been profiled. A real `.pbix` has not been generated or tested. The current build environment does not include Power BI Desktop or a verified PBIX conversion runtime. No PBIX placeholder or renamed source artifact will be presented as a PBIX.

## Dataset at a glance

The workbook contains three sheets:

| Sheet | Rows | Columns | Purpose |
|---|---:|---:|---|
| `Orders` | 9,994 | 20 | Order-line sales transactions |
| `Return` | 296 | 2 | Returned order IDs |
| `People` | 4 | 2 | Region-to-person mapping |

Verified source totals: **2,297,200.86 Sales**, **286,397.02 Profit**, **37,873 units**, **5,009 distinct orders**, **793 customers**, and **296 returned orders**. Order dates run from **2014-01-03 through 2017-12-30**. The amount currency is not identified in the workbook, so values are not labelled as USD.

See [the full data profile](docs/DATA_PROFILE.md) and [data-quality findings](docs/DATA_QUALITY.md).

## Main findings and data-quality gates

- West has the highest regional sales (725,457.82); South has the lowest (391,721.91).
- Technology has the largest category-level sales and profit totals.
- Tables, Bookcases, and Supplies show negative sub-category profit totals in this extract.
- `Ship Date` is text with 8–10 digit strings and no verified common parsing rule; shipping-duration analysis is blocked.
- 32 Product IDs map to multiple Product Names; Product ID alone is not a reliable product dimension key.
- Postal Code has mixed numeric/text storage, including a leading-zero ZIP; it must be normalized as text.
- `Location` alone maps to more than one state in 57 cases; geography requires City + State.
- All 296 unique return order IDs match an order.

No unusual rows are silently deleted. Full treatment is recorded in the quality report.

## Project scope

- Preserve the original workbook locally and keep row-level customer data out of the public repository.
- Reproducible Power Query transformations and a documented cleaning log.
- Validated order-line grain, candidate semantic model, relationships, and date strategy.
- Maintainable DAX measure library with calculation and filter-context notes.
- Executive Power BI dashboard using HTML Content for custom presentation where appropriate and genuine data-bound/native chart interactions where tested.
- Independent desktop and mobile layouts, slicer/chart QA, refresh/reopen tests, and PBIX release publishing.

## Repository map

- `docs/` — data profile, data-quality findings, semantic model, dashboard specification, HTML Content implementation notes, validation status.
- `power-query/` — reproducible Power Query M query definitions.
- `dax/` — calculated-table and measure definitions.
- `reports/` — aggregate-only findings; no customer-level records.
- `data/raw/` — local-only source workbook location (ignored by Git).

## HTML Content direction

The project uses the official HTML Content visual by Daniel Marsh-Patrick as a candidate for custom presentation. The current 2.0 documentation describes two editions: Regular and Secure. Context-enabled data rows can cross-filter other visuals when the Context data role contains suitable fields and the visual's cross-filter property is enabled. A single-measure HTML string does not provide individual data-row context. See [HTML Content implementation notes](docs/HTML_CONTENT_IMPLEMENTATION.md) and [dashboard interaction requirements](docs/DASHBOARD_SPEC.md).

No edition is claimed as installed or tested until inspected in the target Power BI Desktop environment. Native Power BI slicers remain the filter controls. Every required data-mark interaction must pass end-to-end tests.

## Privacy and licensing

The supplied workbook is not committed. It contains customer names and row-level transaction records. The raw workbook belongs in the local `data/raw/` folder only. Confirm redistribution rights before publishing source data or row-level extracts.

## Open the project

1. Keep a local copy of the source workbook and place it in `data/raw/`.
2. In Power BI Desktop, create a text parameter named `SourceFilePath` containing the workbook's full local path.
3. Apply the M queries under `power-query/` and validate the Power Query outputs.
4. Create the relationships documented in [the semantic model design](docs/SEMANTIC_MODEL.md).
5. Add calculated tables and measures under `dax/` only after the source tables and relationships are validated.
6. Implement the pages and interaction requirements in [the dashboard specification](docs/DASHBOARD_SPEC.md).
7. Complete every required test in [the validation checklist](docs/VALIDATION_STATUS.md) before publishing.

## Validation and release

| Check | Status |
|---|---|
| Full workbook inventory and profiling | PASS |
| Row ID uniqueness / exact duplicate check | PASS |
| Returns-to-orders key match | PASS |
| Product ID-to-name mapping | FAIL / unresolved |
| Ship Date parsing | FAIL / unresolved |
| Power Query M runtime | NOT TESTED |
| DAX and semantic model runtime | NOT TESTED |
| HTML Content rendering and cross-filtering | NOT TESTED |
| Native slicer and chart interactions | NOT TESTED |
| Desktop and mobile layouts | NOT TESTED |
| PBIX generation, reopen, and refresh | NOT TESTED / blocked |
| GitHub PBIX release and direct download verification | NOT TESTED |

A PBIX link will be added only after a real `.pbix` is generated, reopened, validated, uploaded, and its exact download is verified. PBIP, source code, JSON, screenshots, or ZIP files are not substitutes for that deliverable.
