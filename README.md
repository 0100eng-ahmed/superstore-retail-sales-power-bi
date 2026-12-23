# Superstore Retail Sales — Power BI Analytics

An end-to-end Power BI analytics project based on the supplied U.S. retail Superstore workbook. The project is built around verified source data, a documented semantic model, reviewed DAX definitions, and an executive dashboard source with native Power BI charts and explicit interaction definitions.

> **Current status: PARTIAL — PBIX RELEASE GATE NOT PASSED.** The PBIP source project has been generated and statically validated. A real `.pbix` has not been generated, opened, refreshed, or tested. The current build environment does not include Power BI Desktop or a verified PBIX conversion runtime. No PBIX placeholder or renamed source archive is presented as a PBIX.

## Download the source project

- **[Download the PBIP ZIP source package](https://github.com/0100eng-ahmed/superstore-retail-sales-power-bi/releases/latest/download/SuperstoreRetail-PBIP-project.zip)** — report, semantic model, TMDL definitions, theme, and project README.
- Supporting Power Query, DAX, data profile, model notes, dashboard specification, and validation status are also available in the repository folders below.

Download and extract the ZIP package using File Explorer or 7-Zip, then open `SuperstoreRetail.pbip` in Power BI Desktop. The source project is **not** a PBIX file. It requires Power BI Desktop for model/report runtime validation and the final Save As `.pbix` step.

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

## Implemented PBIP source

The generated report source contains:

- **7 semantic-model tables** and **6 single-direction relationships**.
- **3 report pages:** Executive Overview, Product Performance, and Regional & Returns.
- **24 report visuals**, including an HTML Content Secure executive KPI strip, native Power BI KPI card, native analytic charts, and native slicers.
- **36 explicit source-to-target DataFilter interaction definitions** between relevant report visuals.
- A premium light executive theme, shared Power Query workbook parameter, and DAX calculations for sales, profit, margins, order/customer counts, returns, and time intelligence.

The analytical data marks use native Power BI charts so selecting a bar/point can use the report's normal selection/filter mechanism. HTML Content is used for presentation, not as a fake click-handler chart. The HTML Content Secure edition is referenced in the PBIR source, but the visual's installation, rendering, and Context/cross-filter settings must still be confirmed in the target Power BI Desktop runtime.

## Repository map

- `docs/` — data profile, data-quality findings, semantic model, dashboard specification, HTML Content implementation notes, validation status.
- `power-query/` — reusable Power Query M query definitions.
- `dax/` — calculated-table and measure definitions.
- `reports/` — aggregate-only findings and workbook profile; no customer-level records.
- `scripts/` — aggregate-only workbook profiler and PBIP/profile static validators.
- `data/raw/` — local-only source workbook location (ignored by Git).
- `artifacts/` — downloadable PBIP source archives. The ZIP is published as a GitHub Release asset.

## HTML Content direction

The project uses the official HTML Content visual by Daniel Marsh-Patrick for custom presentation. The current 2.0 documentation describes Regular and Secure editions. Context-enabled data rows can cross-filter other visuals when the Context data role contains suitable fields and the visual's cross-filter property is enabled. A single-measure HTML string does not provide individual data-row context. See [HTML Content implementation notes](docs/HTML_CONTENT_IMPLEMENTATION.md) and [dashboard interaction requirements](docs/DASHBOARD_SPEC.md).

No edition is claimed as installed or runtime-tested until inspected in the target Power BI Desktop environment. Native Power BI slicers remain the filter controls. Every required data-mark interaction must pass end-to-end tests.

## Privacy and licensing

The supplied workbook is not committed. It contains customer names and row-level transaction records. The raw workbook belongs in the local `data/raw/` folder only. Confirm redistribution rights before publishing source data or row-level extracts.

## Open the project

1. Download and extract the generated PBIP project archive.
2. Keep a local copy of the source workbook and place it in `data/raw/`.
3. Open the `.pbip` file in Power BI Desktop.
4. Set the text parameter `SourceFilePath` to the full local workbook path.
5. Refresh Power Query and verify all row counts and key tests.
6. Inspect the model relationships and date table; resolve the documented Product ID and Ship Date quality issues before enabling affected analyses.
7. Confirm the HTML Content Secure visual is available; verify rendering and sanitizer diagnostics.
8. Test native chart selections, clear-selection, combined slicers, and the interaction matrix.
9. Follow `docs/MOBILE_LAYOUT_SPEC.md` and author the separate phone layout in Power BI Mobile layout view. The phone layout is specified but not yet authored or runtime-tested.
10. Save As a real `.pbix`, close and reopen it, refresh, and complete the release checklist before publishing.

## Static validation results

The checked-in project validator has passed:

| Check | Result |
|---|---|
| PBIP/PBIR JSON parsing | PASS — 36 files |
| Semantic model structure | PASS — 7 TMDL tables |
| Relationship checks | PASS — 6 one-direction relationships |
| Visuals and references | PASS — 3 pages / 24 visuals |
| Cross-filter definitions | PASS — 36 explicit DataFilter interactions |
| HTML Content Secure binding | PASS — source configuration check |
| Source workbook profile | PASS — 16/16 checks |
| Source workbook privacy scan | PASS — raw XLSX excluded from the source package |

Run the published checks from the repository root:

```bash
python scripts/validate_project_static.py
python scripts/validate_profile.py
python -m py_compile scripts/*.py
```

To regenerate the aggregate-only profile from the local workbook:

```bash
python scripts/profile_workbook.py "path/to/1- Raw Data - Business Data Set(2).xlsx" --output reports/profile_run.json
python scripts/validate_profile.py reports/profile_run.json
```

These are **static source checks**, not Power BI Desktop runtime tests.

## Final release checklist

| Check | Status |
|---|---|
| Full workbook inventory and profiling | PASS |
| Row ID uniqueness / exact duplicate check | PASS |
| Returns-to-orders key match | PASS |
| Product ID-to-name mapping | FAIL / unresolved |
| Ship Date parsing | FAIL / unresolved |
| PBIP/PBIR JSON static validation | PASS |
| TMDL static structure / relationship references | PASS |
| Power Query M runtime | NOT TESTED |
| DAX and semantic model runtime | NOT TESTED |
| HTML Content installed / rendering | NOT TESTED |
| Native slicer and chart interactions | NOT TESTED |
| Desktop layout visual review | NOT TESTED |
| Mobile layout | NOT TESTED / not authored |
| PBIX generation, reopen, and refresh | BLOCKED / NOT TESTED |
| GitHub PBIX release and direct download verification | NOT TESTED |

The user accepted the ZIP containing the editable PBIP source project as this handover's output format. The ZIP is not a PBIX. Power Query/DAX runtime, report rendering, chart/slicer acceptance tests, and mobile layout rendering remain NOT TESTED until Power BI Desktop is used.
