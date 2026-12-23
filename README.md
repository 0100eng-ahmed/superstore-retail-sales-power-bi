# Superstore Retail Sales | Power BI Analytics

An end-to-end retail analytics project built from the supplied Superstore workbook. It includes a documented semantic model, Power Query transformations, DAX measure definitions, a three-page Power BI report source, and repeatable data/source validation.

> **Project release: PUBLISHED — PBIP source ZIP.** The download is an editable Power BI Project (`.pbip`) packaged as a ZIP. It is not a `.pbix`. The source package passed its automated data-profile, PBIR/JSON, TMDL inventory, Python syntax, and ZIP-integrity checks. Power BI Desktop refresh, live DAX/Power Query execution, visual rendering, genuine chart-selection acceptance tests, and the actual phone layout are not tested in this environment.

## Download

**[Download the released project ZIP](https://github.com/0100eng-ahmed/superstore-retail-sales-power-bi/releases/download/pbip-source-2dc64cd/SuperstoreRetail-PBIP-project.zip)**

[View the GitHub Release](https://github.com/0100eng-ahmed/superstore-retail-sales-power-bi/releases/tag/pbip-source-2dc64cd) · [Browse the source repository](https://github.com/0100eng-ahmed/superstore-retail-sales-power-bi)

| Release detail | Value |
|---|---|
| File | `SuperstoreRetail-PBIP-project.zip` |
| Size | 106,481 bytes |
| SHA-256 | `45729f4bf05297f5d763b31e92174677ea74bfe577fd09f8fc93a9e0a11fcb64` |
| Format | ZIP containing editable `.pbip` source |

## Project contents

- **3 report pages:** Executive Overview, Product Performance, and Regional & Returns.
- **7 semantic-model tables** and **6 single-direction relationships**.
- **24 report visuals**, including native analytical charts and native slicers.
- **36 explicit DataFilter interaction definitions** between relevant report visuals.
- One HTML Content Secure KPI strip for presentation; it is not used to imitate native chart selection.
- Power Query M, DAX definitions, TMDL/PBIR source, theme, data-quality documentation, aggregate analysis, and validation scripts.
- A separate mobile-layout design specification at `docs/MOBILE_LAYOUT_SPEC.md`; the actual phone layout has not yet been authored or tested.

## Dataset overview

The source workbook contains three sheets:

| Sheet | Rows | Columns | Grain / role |
|---|---:|---:|---|
| `Orders` | 9,994 | 20 | Order-line sales transactions |
| `Return` | 296 | 2 | Returned order IDs |
| `People` | 4 | 2 | Region-to-person mapping |

Verified aggregates: **2,297,200.86 Sales**, **286,397.02 Profit**, **37,873 units**, **5,009 distinct orders**, **793 customers**, and **296 returned orders**. Order dates range from **2014-01-03 to 2017-12-30**. The workbook does not identify a currency; monetary values are therefore not labelled as USD.

## Evidence-based findings and known data issues

- West has the highest regional sales (725,457.82); South has the lowest (391,721.91).
- Technology has the largest category-level sales and profit totals.
- Tables, Bookcases, and Supplies have negative sub-category profit totals in this extract.
- `Ship Date` is text with inconsistent 8–10 digit encodings; it is excluded from shipping-duration calculations.
- 32 Product IDs have multiple Product Names. The report uses a product-variant key rather than assuming Product ID uniquely identifies a product label.
- Postal Code is mixed numeric/text data, including a leading-zero ZIP; it is handled as text.
- `Location` alone is not a reliable geographic key; City + State is required.
- All 296 unique returned-order IDs match an order.

See [DATA_PROFILE.md](docs/DATA_PROFILE.md), [DATA_QUALITY.md](docs/DATA_QUALITY.md), and [SEMANTIC_MODEL.md](docs/SEMANTIC_MODEL.md) for details. No unusual records are silently deleted.

## Model and report design

The report uses native Power BI bar, column, and line charts for analytical data marks, allowing the Power BI report interaction model to handle data-point selections. Native slicers are the filter controls. The HTML Content Secure visual is limited to KPI presentation; SVG/HTML clicks are not represented as native cross-filter interactions.

All 36 intended `DataFilter` interaction definitions are present in the PBIR source, but actual mark-selection, clear-selection, slicer-combination, and KPI recalculation behavior still needs end-to-end verification in Power BI Desktop.

## Open the project

1. Download and extract the ZIP package.
2. Keep a local copy of the source workbook. The raw workbook is intentionally excluded from this public package because it contains customer names and transaction-level data.
3. Open `SuperstoreRetail.pbip` in Power BI Desktop.
4. Set the Power Query text parameter `SourceFilePath` to the full path of your local workbook.
5. Refresh and reconcile the row counts and headline measures against the source.
6. Verify the semantic-model relationships, date table, and HTML Content Secure visual in Desktop.
7. Test chart selections, clearing selections, and combined native slicers against the interaction specification.
8. Author the separate phone layout using Power BI Mobile layout view, following `docs/MOBILE_LAYOUT_SPEC.md`.

## Validation

| Check | Result | Evidence |
|---|---|---|
| Full workbook profile | PASS | 16/16 profile checks |
| Orders row identity / exact duplicates | PASS | Row ID unique; no exact duplicate Orders rows |
| Return referential integrity | PASS | 296 returned IDs; zero unmatched |
| PBIP/PBIR JSON | PASS | 36 files parsed |
| TMDL inventory / relationships | PASS | 7 tables; 6 relationships; 75 lineage tags |
| Report inventory | PASS | 3 pages; 24 visuals; 36 DataFilter definitions |
| Python source syntax | PASS | `python -m py_compile scripts/*.py` |
| ZIP integrity | PASS | `unzip -t` completed without errors |
| Published asset checksum | PASS | SHA-256 agrees with Release metadata |
| Power Query / DAX runtime | NOT TESTED | Requires Power BI Desktop / model runtime |
| Visual rendering / slicer and chart interactions | NOT TESTED | Requires Power BI Desktop |
| Mobile report layout | DESIGN SPECIFIED; NOT TESTED | Phone layout not authored |

Run the available checks from the extracted project root:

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

Static checks do not prove Power BI Desktop can refresh or render the project. See [VALIDATION_STATUS.md](docs/VALIDATION_STATUS.md) for the detailed status and [DASHBOARD_SPEC.md](docs/DASHBOARD_SPEC.md) for the page and interaction plan.

## Privacy

The original workbook is not included in the public repository or release ZIP. It contains names and row-level transactions. Only aggregate findings and validation outputs are published. Confirm redistribution rights before making source records public.

## Maintenance

The project is released on the `main` branch and as a GitHub Release asset. Future visual, modeling, DAX, or data-quality improvements can be made in follow-up commits and released as a new version.
