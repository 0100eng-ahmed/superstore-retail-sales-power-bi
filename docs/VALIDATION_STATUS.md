# Validation and release status

**Delivery format:** a ZIP containing the editable `.pbip` report/model source **and** the synthetic Excel workbook. It is not a compiled `.pbix` file.

## Public download

- [Latest complete PBIP + synthetic data ZIP](https://github.com/0100eng-ahmed/superstore-retail-sales-power-bi/releases/latest/download/SuperstoreRetail-PBIP-project.zip)
- [Synthetic workbook only](https://github.com/0100eng-ahmed/superstore-retail-sales-power-bi/releases/latest/download/SuperstoreRetail_Synthetic_Data.xlsx)
- [Latest release](https://github.com/0100eng-ahmed/superstore-retail-sales-power-bi/releases/latest)

## Automated source and data checks

The release workflow regenerates the synthetic workbook, profiles it, validates the data contract, validates PBIP/PBIR JSON and TMDL inventory, checks that relationship declarations contain no unsupported `///` description annotations, compiles the Python scripts, packages the ZIP, and checks archive integrity.

The previous PBIP package produced the Power BI Desktop error `Property 'description' is unknown and is not expected in the situation it appears.` Its root cause was a TMDL triple-slash description immediately above each `relationship` declaration. The new package build removes those six annotations; the explanatory text remains in `docs/SEMANTIC_MODEL.md`. This addresses the reported model-load error at the source-file level. The full runtime open/refresh still needs to be rechecked in Power BI Desktop.

Expected structure:
- Orders: 9,994 rows and 20 columns.
- Return: 296 rows and 2 columns.
- People: 4 rows and 2 columns.
- Semantic model: 7 tables and 6 relationships.
- Report: 3 pages, 24 visuals, and 36 explicit DataFilter interaction definitions.
- Only the generated synthetic workbook is allowed in the release ZIP. The original uploaded workbook is excluded.

## First-open step

After extracting the ZIP, open `SuperstoreRetail/SuperstoreRetail.pbip` in Power BI Desktop. Set `SourceFilePath` in Manage Parameters to the full local path of `data/synthetic/SuperstoreRetail_Synthetic_Data.xlsx`, then Close & Apply and refresh.

## Not tested in this environment

Power BI Desktop refresh, live Power Query/DAX execution, TMDL deployment, HTML Content Secure rendering, rendered visual layout, actual chart/slicer cross-filter behavior, phone/mobile layout authoring/rendering, and PBIX creation/reopen have not been performed here. Static validation is not a substitute for these runtime tests.
