# Code audit and regression safeguards

## Audit findings and corrections

1. **Unsupported TMDL relationship descriptions:** six `///` annotations directly above relationship declarations became `description` metadata. The Power BI Desktop build reported that `SingleColumnRelationship` does not support this property. The release staging step removes the six known legacy annotations (or accepts an already-clean source), rejects any unexpected count, and keeps explanations in this documentation.
2. **Source workbook path guard:** the shared `SourceWorkbook` expression now raises a readable Power Query error when `SourceFilePath` is empty, instead of failing with a generic file-path error.
3. **Power Query reference drift:** `power-query/Orders.m` now matches the embedded TMDL partition, including date-serial rounding, explicit digit-list postal-code normalization, derived `Country` and `City`, and `Product Variant Key`. A new `DimProductVariant.m` reference mirrors the derived product dimension.
4. **DAX reference drift:** `dax/Measures.dax` matches all 19 embedded TMDL measures by both name and normalized formula.
5. **Dimension DAX drift:** `dax/ModelTables.dax` now mirrors the output columns of the embedded dimension tables and is labelled as a rebuild/reference alternative, not a script to run on top of the active PBIP model.
6. **Generated build files:** `.gitignore` excludes Python caches and temporary files. The release workflow removes `__pycache__` and `.pyc` files after compilation and checks the final archive for them.
7. **PBIR field and layout checks:** each visual's field references are checked against the TMDL table/column/measure inventory. Visual IDs, page IDs, canvas bounds, expected visual inventory, and chart-to-visual interaction matrix are checked.
8. **M invalid identifier:** the embedded `DimProductVariant` partition used `[Sub-Category]`. A hyphen is an operator, not part of an unquoted generalized identifier; the reference and release staging now use `[#"Sub-Category"]`. The audit scans every standalone M file and embedded M partition for unquoted punctuation in field selectors.
9. **TMDL measure expression indentation:** the 19 measure definitions placed each DAX expression on the line after `=` at the same indentation level as `formatString` and `displayFolder`. TMDL consequently treated `formatString` as if it were part of the DAX expression, producing the exact `The syntax for 'formatString' is incorrect` error shown in Power BI Desktop. Release staging now indents the entire DAX expression one tab deeper than its direct measure properties. A regression check verifies this for every multiline measure.
10. **Synthetic-data separation:** validation permits only the generated synthetic workbook in the public ZIP. The original workbook, PBIX binaries, temporary files, and raw legacy spreadsheets are rejected.

## Dashboard visual refresh

The three-page report now uses a unified application-style layout inspired by the supplied reference image: a deep navy left rail, a compact white search/header bar, a light gray-blue canvas, aligned white panels, rounded corners, and restrained shadows. The Executive Overview uses four native KPI cards, an annual performance chart, region comparison, product-category donut, monthly trend, and a right-side returns/data-source panel. Product Performance and Regional & Returns share the same shell and spacing.

The source dashboard's figures, currency, and Brazil-specific geography/ERP/CRM labels were not copied. The design is populated from the project's synthetic Superstore fields. The synthetic location labels are not geographic coordinates, so the reference map was translated into a regional comparison chart. HTML Content Secure renders only the static shell and panel styling; KPI cards, slicers, and analytical charts remain native Power BI visuals.

## Automated checks

Run these commands from the extracted `SuperstoreRetail` directory:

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

Latest local audit results:

| Area | Result |
|---|---:|
| Synthetic workbook profile | 33/33 assertions |
| Synthetic return/TREATAS data-behavior simulation | 10/10 assertions across 1,328 dimension groups |
| PBIP/PBIR JSON files | 45 parsed |
| TMDL tables / columns / measures | 7 / 50 / 19 |
| Lineage tags | 75 unique |
| Active single-direction relationships | 6 |
| Report pages / visuals / interactions | 3 / 33 / 70 |
| DAX name + formula parity | 19/19 measures |
| TMDL multiline measure indentation | 19/19 measures |
| Power Query script parity | Orders, People, Returns, DimProductVariant |
| PBIR model field references | All 33 visuals checked |
| Visual canvas bounds / interaction matrix | All checked |
| Python compilation | Pass |
| Python cache / raw-data / PBIX hygiene | Pass |
| ZIP archive integrity | Pass in release workflow |

The TMDL indentation check is based on Microsoft's documented multiline expression rules. The release build applies the indentation correction to the extracted PBIP model before validation. The data-behavior simulation models the expected set projection used by `TREATAS`; it is not an execution of the DAX engine. Static DAX comparison proves that the reference file matches the TMDL formula text, not that the formula runs successfully in the Tabular engine.

## What remains unverified

These checks do not host the Power BI Tabular engine, DAX engine, Power Query engine, HTML Content Secure visual host, or Power BI Desktop. Therefore they do not prove successful Desktop opening, actual model refresh, live DAX execution, HTML visual rendering, chart-point selection/clearing, real slicer cross-filtering, export behavior, or mobile layout. Those remain Windows Power BI Desktop acceptance tests and are marked **NOT TESTED** until run on a supported Desktop installation.
