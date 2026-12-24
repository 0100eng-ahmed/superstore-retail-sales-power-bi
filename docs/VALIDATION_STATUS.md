# Validation and release status

**Delivery format:** a ZIP containing the editable `.pbip` report/model source **and** the synthetic Excel workbook. It is not a compiled `.pbix` file.

## Public download

- [Latest complete PBIP + synthetic data ZIP](https://github.com/0100eng-ahmed/superstore-retail-sales-power-bi/releases/latest/download/SuperstoreRetail-PBIP-project.zip)
- [Synthetic workbook only](https://github.com/0100eng-ahmed/superstore-retail-sales-power-bi/releases/latest/download/SuperstoreRetail_Synthetic_Data.xlsx)
- [Latest release](https://github.com/0100eng-ahmed/superstore-retail-sales-power-bi/releases/latest)

## Automated source and data checks

The release workflow regenerates the synthetic workbook, profiles it, runs 33 data-profile assertions and a 10-check TREATAS behavior simulation across 1,328 dimension groups, validates PBIP/PBIR JSON and TMDL inventory, checks that all 18 multiline DAX measure expressions are indented deeper than their TMDL metadata properties, compares all 18 DAX reference formulas with embedded TMDL, compares all four standalone Power Query scripts (Orders, People, Returns, DimProductVariant) with their embedded partitions and scans all M expressions for unquoted punctuation in field selectors, checks PBIR visual field bindings/canvas bounds/interaction matrices, checks relationship descriptions, compiles Python scripts, removes bytecode caches, packages the ZIP, and checks archive integrity.

The previous PBIP package produced the Power BI Desktop error `Property 'description' is unknown and is not expected in the situation it appears.` Its root cause was a TMDL triple-slash description immediately above each `relationship` declaration. The release staging step removes the six known legacy annotations before validation and the final ZIP; it fails if it sees an unexpected count or any remaining relationship-level `///` or explicit `description` metadata. The explanatory text remains in `docs/SEMANTIC_MODEL.md`. The `DimProductVariant` M partition was also found to contain `[Sub-Category]`, which Power Query parses as an invalid field identifier because the hyphen must be quoted. Release staging now changes it to `[#"Sub-Category"]`; the lexical audit rejects recurrence. The screenshot error `The syntax for 'formatString' is incorrect` came from multiline measure expressions being at the same indentation level as `formatString` and `displayFolder`. The release build now indents all 18 DAX measure bodies one level deeper than their properties and adds a regression check for this TMDL rule. The full runtime open/refresh still needs to be rechecked in Power BI Desktop.

Expected structure:
- Orders: 9,994 rows and 20 columns.
- Return: 296 rows and 2 columns.
- People: 4 rows and 2 columns.
- Semantic model: 7 tables and 6 relationships.
- Report: 3 pages, 24 visuals, and 36 explicit DataFilter interaction definitions.
- Only the generated synthetic workbook is allowed in the release ZIP. The original uploaded workbook is excluded.

## First-open step

After extracting the ZIP, open `SuperstoreRetail/SuperstoreRetail.pbip` in Power BI Desktop. Set `SourceFilePath` in Manage Parameters to the full local path of `data/synthetic/SuperstoreRetail_Synthetic_Data.xlsx`, then Close & Apply and refresh.

## Additional cross-file audit

The `docs/CODE_AUDIT.md` report describes the regression suite. It now checks DAX names and normalized formulas against all 18 embedded measures, M query parity for Orders/People/Returns, PBIR field references against model columns/measures, canvas bounds, visual IDs, chart interaction matrix completeness, source workbook and synthetic-data disclosure, and generated cache/package hygiene. The most recent local run passed 33/33 synthetic profile assertions, 10/10 semantic data-behavior assertions across 1,328 groups, and all static/code-audit checks.

## Not tested in this environment

Power BI Desktop refresh, live Power Query/DAX execution, TMDL deployment, HTML Content Secure rendering, rendered visual layout, actual chart/slicer cross-filter behavior, phone/mobile layout authoring/rendering, and PBIX creation/reopen have not been performed here. Static validation is not a substitute for these runtime tests.
