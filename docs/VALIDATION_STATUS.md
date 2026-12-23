# Validation and release status

**Overall status: PARTIAL — PBIX RELEASE GATE NOT PASSED.**

This project contains a generated PBIP source scaffold, a TMDL semantic model, PBIR report pages, Power Query and DAX definitions, aggregate workbook profiling, and repeatable static validation scripts. It is not yet a Power BI Desktop-tested report or a PBIX release.

## Environment capability check

The active build runtime is Linux. Python, openpyxl, LibreOffice, and the GitHub connector are available. Power BI Desktop, PowerShell, pbi-tools, a Tabular/DAX runtime, an XMLA model connection, and a supported PBIX conversion engine are not available in this runtime. LibreOffice is not a substitute for generating or validating a Power BI .pbix.

Microsoft's PBIP project is a source-control format. Producing a PBIX from PBIP requires Power BI Desktop's Save As workflow. No unsupported conversion was used. See [Power BI project files](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview) and [TMDL view / PBIP](https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-tmdl-view).

## Completed execution checkpoints

| Stage | Status | Evidence |
|---|---|---|
| Repository identity and access | PASS | Exact repo `0100eng-ahmed/superstore-retail-sales-power-bi`; authenticated identity matches owner; Admin and Push true |
| Repository preservation / safe workspace | PASS | Repository was empty; `project-foundation` branch created; Draft PR #1 opened to `main`; no user files or history overwritten |
| Description | PASS | Repository description matches the description agreed before creation |
| Topics | NOT DONE | No repository topics/settings write action was exposed by the connected GitHub toolset |
| Full workbook inventory | PASS | Orders 9,994×20; Return 296×2; People 4×2 |
| Full workbook profiling | PASS | `scripts/profile_workbook.py` inspected every populated row; aggregate-only output produced |
| Profile reconciliation | PASS | `scripts/validate_profile.py`: 16/16 checks passed against the source baseline |
| Data-quality / grain checks | PASS with disclosed exceptions | Row ID unique; no exact duplicate Orders rows; 8 repeated Order ID/Product ID pairs; product and ship-date exceptions documented |
| Return referential integrity | PASS | 296 unique returned order IDs; zero unmatched IDs |
| PBIP / PBIR source generation | PASS (generated source) | Three-page PBIP source project generated in a clean test directory |
| PBIP static structure | PASS | `scripts/validate_project.py`: 36 JSON/PBIP/PBIR files parsed; 7 TMDL tables; 75 unique lineage tags; 6 single-direction relationships; 24 visuals; 36 DataFilter interactions; zero static errors |
| Project regeneration smoke test | PASS (static) | Builder run with `--output-dir` into a clean test directory; static validator passed there too |
| Python syntax checks | PASS | `python -m py_compile scripts/*.py` |
| Power Query M engine | NOT TESTED | M queries reference one shared workbook connection; no Power Query engine/Power BI Desktop available |
| DAX engine / query execution | NOT TESTED | Measures and references statically reviewed; no DAX/Tabular engine available |
| TMDL model parse / deployment | NOT TESTED | TMDL metadata and references structurally checked; no Tabular model runtime available |
| HTML Content edition / install | RESEARCHED, NOT INSTALLED/VERIFIED | PBIR targets published HTML Content Secure GUID; installed version and Desktop behavior not inspectable in this runtime |
| Visual render / typography / clipping | NOT TESTED | Requires Power BI Desktop rendering |
| Native chart-to-chart cross-filter | NOT TESTED | 36 explicit PBIR DataFilter interactions authored; end-to-end selection/clear tests require Desktop |
| Native slicers / combined filters | NOT TESTED | Slicers authored as native dropdown visuals; runtime tests remain outstanding |
| KPI/chart reconciliation in Desktop | NOT TESTED | Source totals reconciled independently; rendered report values still need Desktop comparison |
| Desktop layout | STATIC LAYOUT ONLY | 1280×720 page geometry and visual bounds validated; no rendered screenshot |
| Mobile layout | DESIGN SPECIFIED; NOT AUTHORED / NOT TESTED | Separate phone layout remains required |
| Refresh / reopen test | NOT TESTED | No PBIX or refreshed model available |
| PBIX artifact | NOT INCLUDED — user accepted PBIP ZIP source package | No real PBIX generated; Power BI Desktop or a supported conversion runtime unavailable |
| GitHub ZIP source package | TO BE PUBLISHED BY VERIFIED RELEASE WORKFLOW | No verified PBIX exists; Release asset upload not attempted |

## Static validator output

The repeatable validator currently reports:

- 36 JSON/PBIP/PBIR files parse successfully.
- 7 TMDL tables with 75 unique lineage tags.
- 6 single-direction relationships whose endpoints resolve to declared one-side key columns.
- 3 report pages, 24 visuals, and 36 explicit DataFilter interactions.
- Exactly one HTML Content Secure visual; analytic charts use native Power BI chart types.
- No raw .xlsx file is included in the project source directory.
- Zero static validation errors.

Run from the extracted PBIP project root (the PBIP archive contains the report/model; the supporting scripts and aggregate profile are in the repository tree):

```bash
python scripts/validate_project_static.py
python scripts/validate_profile.py
python -m py_compile scripts/*.py
```

To profile the local workbook again without emitting row-level customer data:

```bash
python scripts/profile_workbook.py "/path/to/1- Raw Data - Business Data Set.xlsx" --output reports/profile_run.json
python scripts/validate_profile.py reports/profile_run.json
```

The public repository includes the static validator, workbook profiler, aggregate-only profile JSON, and profile reconciliation script. The PBIP report/model archive is generated source; it still needs Power BI Desktop for model refresh, rendering, and final PBIX save.

## PBIP source package

The PBIP archive is stored in the repository at [artifacts/SuperstoreRetail-PBIP-project.tar.xz](../artifacts/SuperstoreRetail-PBIP-project.tar.xz). Its Git blob SHA is `35547e4e0ab3103169411aec14a5b29e32083686` and the verified archive size is 11,432 bytes. The original raw Excel workbook is deliberately excluded.

## Remaining release gates

A page and project cannot be accepted until all of these pass in a supported Power BI environment:

1. Open `SuperstoreRetail.pbip` in Power BI Desktop and resolve compatibility or missing-visual prompts.
2. Set `SourceFilePath` to the local workbook path and successfully refresh the model.
3. Verify actual row counts, model columns, key uniqueness, relationship cardinality, active status, and filter direction.
4. Confirm `DimDate[Date]` is recognized as the date table and time-intelligence calculations execute correctly.
5. Execute all DAX measures against the model and reconcile KPI/chart values under identical filters.
6. Verify HTML Content Secure is installed, renders correctly, and has no sanitizer removals affecting the KPI layout.
7. Test chart mark selection, multi-selection where supported, clear selection, each slicer independently, combined slicers, and unrelated-visual exclusions.
8. Author and test a distinct phone/mobile layout.
9. Reopen and refresh the report; inspect performance and edge cases.
10. Use Power BI Desktop Save As to create a real .pbix, reopen it, confirm validity, and test visuals and slicers again.
11. Upload the exact tested PBIX to a GitHub Release or reliable repository download location and verify the uploaded file name, size, and download URL.

## Current blocker

The current build runtime does not contain Power BI Desktop and there is no connected Power BI model or supported PBIX conversion service. I will not rename PBIP, source files, an archive, or a screenshot to .pbix. The PBIP source project is a valid interim artifact, but the mandatory PBIX release gate remains **NOT PASSED** until the steps above are completed in Power BI Desktop.
