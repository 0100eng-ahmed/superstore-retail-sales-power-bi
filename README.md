# Superstore Retail Sales | Power BI Analytics

An end-to-end Power BI report source package built around a **fully synthetic Superstore-style retail dataset**. The ZIP contains the editable Power BI Project (`.pbip`) and the Excel workbook required to populate its model.

> **Data disclosure:** The included Excel file is generated synthetic demo data. Customer names, IDs, orders, products, managers, locations, sales, quantities, discounts, profits, and return rows are fictional. They are not the original uploaded workbook and must not be presented as original business results.
>
> **Project format:** The download contains a `.pbip` project, not a compiled `.pbix` file. Power BI Desktop runtime refresh, report rendering, and actual interactions still require validation in Power BI Desktop.
> **TMDL compatibility:** Relationship objects are emitted without `///` description annotations. In TMDL, `///` becomes a model-object description, but a `SingleColumnRelationship` does not support that property; relationship explanations are kept in the documentation instead.
>
> **Power Query identifier safety:** M references columns containing punctuation, such as `Sub-Category`, with quoted field identifiers such as `[#"Sub-Category"]` so the hyphen is not parsed as an operator.

## Download

**[Download the complete PBIP project + synthetic dataset ZIP](https://github.com/0100eng-ahmed/superstore-retail-sales-power-bi/releases/latest/download/SuperstoreRetail-PBIP-project.zip)**

[Download the synthetic Excel workbook only](https://github.com/0100eng-ahmed/superstore-retail-sales-power-bi/releases/latest/download/SuperstoreRetail_Synthetic_Data.xlsx) · [Open the latest GitHub Release](https://github.com/0100eng-ahmed/superstore-retail-sales-power-bi/releases/latest) · [Browse the repository](https://github.com/0100eng-ahmed/superstore-retail-sales-power-bi)

## What is inside the ZIP

After extracting, open `SuperstoreRetail/SuperstoreRetail.pbip`. The same folder contains the report, semantic model, DAX, Power Query, documentation, validation scripts, the synthetic-data generator, and `data/synthetic/SuperstoreRetail_Synthetic_Data.xlsx`. The `.pbip` file is included at that path; it is not stored as a standalone PBIX. The synthetic workbook is generated during the release workflow from `scripts/generate_synthetic_data.py` and is included in the ZIP and as a separate release asset.

The workbook contains the same sheet names and column structure expected by the Power Query model:

| Sheet | Data rows | Columns | Grain / role |
|---|---:|---:|---|
| `Orders` | 9,994 | 20 | Synthetic order-line transactions |
| `Return` | 296 | 2 | Synthetic returned order IDs |
| `People` | 4 | 2 | Fictional region-manager mapping |

## Synthetic dataset snapshot

| Measure | Synthetic value |
|---|---:|
| Sales | 2,130,293.92 |
| Profit | 274,162.99 |
| Quantity | 64,862 |
| Distinct orders | 5,009 |
| Synthetic customers | 793 |
| Synthetic products | 500 |
| Returned orders | 296 |
| Profit margin | 12.87% |
| Return-order rate | 5.91% |
| Order date range | 2014-01-01 to 2017-12-31 |

These figures describe only the included generated demo workbook. They do not reproduce totals or findings from the originally uploaded workbook. No currency code is declared, so the project avoids claiming USD or another currency.

## Open and refresh in Power BI Desktop

1. Download the ZIP and **extract the entire folder**. Do not open the PBIP file from inside the ZIP preview.
2. Open `SuperstoreRetail/SuperstoreRetail.pbip` in Power BI Desktop for Windows.
3. In **Transform data → Manage Parameters**, select the text parameter `SourceFilePath`.
4. Set its value to the **full local path** of the included workbook, for example `C:\Users\YourName\Downloads\SuperstoreRetail\data\synthetic\SuperstoreRetail_Synthetic_Data.xlsx`. Use the actual folder where you extracted the ZIP.
5. Select **Close & Apply**, then refresh the model. The path is machine-specific, so it is intentionally not hard-coded into the public project. If you move the extracted folder, update the parameter again.
6. If prompted, install/enable **HTML Content Secure** by Daniel Marsh-Patrick.

The workbook is included in the ZIP and also published as a separate release asset, so you do not need to find or download a separate dataset. The one-time `SourceFilePath` setting tells Power BI where the extracted workbook lives on your machine.

## Report and model contents

- 3 report pages: Executive Overview, Product Performance, Regional & Returns.
- 7 semantic-model tables and 6 active, single-direction relationships.
- 33 visuals and 70 explicit chart-to-visual `DataFilter` interaction definitions.
- Native Power BI charts, KPI cards, and slicers for actual report filtering; HTML Content Secure provides the unified navy sidebar/header and right-side context panel styling.
- DAX measure definitions, Power Query M, TMDL model, PBIR report source, theme, profile reports, and validation scripts.
- A mobile-layout design specification; the phone layout is not yet authored/tested in Desktop.

## Dashboard design

The three report pages use one application-style visual system inspired by the supplied reference:

- A deep-navy vertical navigation rail and a compact white search/header bar.
- A light gray-blue report canvas with consistent white panels, rounded corners, and restrained shadows.
- Four native KPI cards and a wide annual performance chart on the Executive Overview.
- Native regional comparison and category-mix charts, plus a monthly sales trend.
- A dark returns/monitoring panel and a data-source summary rail.
- Matching shell, spacing, and colors across Product Performance and Regional & Returns.

All figures and labels are generated from the included synthetic Superstore workbook. The example reference's currency, country, ERP/CRM, and ticket numbers are not copied. Native Power BI visuals retain the analytical fields and filtering; HTML Content Secure is used for the static application shell and context-panel styling, not as a substitute for chart interactions.

## Synthetic-data design and caveats

- The workbook is generated independently with deterministic pseudo-random data and fictional labels.
- It preserves the source workbook's table names, field names, and main row counts so the existing model can load it.
- Product IDs and names are one-to-one in the synthetic version; Ship Date uses a consistent ISO date string; postal codes and geographies are artificial labels.
- Synthetic values are useful for demonstrating report structure and interactions, not for benchmarking real retail performance or validating any original business finding.
- If using the actual original workbook privately, point `SourceFilePath` to that local file instead. Do not upload or publish it unless you have the rights and have removed confidential/customer information.

See [DATA_PROFILE.md](docs/DATA_PROFILE.md), [DATA_QUALITY.md](docs/DATA_QUALITY.md), [SEMANTIC_MODEL.md](docs/SEMANTIC_MODEL.md), and [VALIDATION_STATUS.md](docs/VALIDATION_STATUS.md).

## Validation

From the extracted project root, run:

```bash
python -m pip install -r requirements.txt
python scripts/generate_synthetic_data.py
python scripts/profile_workbook.py data/synthetic/SuperstoreRetail_Synthetic_Data.xlsx --output reports/profile_run.json
python scripts/validate_profile.py
python scripts/validate_semantic_behavior.py
python scripts/validate_project_static.py
python scripts/validate_code_audit.py
python -m py_compile scripts/*.py
```

The automated checks include 33 synthetic-data profile assertions, 10 data-behavior simulations across 1,328 dimension groups, 45 PBIP/PBIR JSON checks, TMDL schema and relationship checks, validation of correct multiline DAX expression indentation for all 19 measures, parity checks for all 19 DAX measures and all 4 Power Query scripts, report field-binding and interaction-matrix checks, Python compilation, and ZIP hygiene/integrity checks. They do not replace an actual refresh or interaction test in Power BI Desktop. See [CODE_AUDIT.md](docs/CODE_AUDIT.md) for the complete scope.
