# Validation and release status

**Release status: PUBLISHED — PBIP SOURCE ZIP.** The user accepted an editable Power BI Project (`.pbip`) packaged as a ZIP as the delivery format. This is not a PBIX file. The source package is published and its GitHub asset metadata and SHA-256 have been verified.

## Published artifact

- Release: [pbip-source-2dc64cd](https://github.com/0100eng-ahmed/superstore-retail-sales-power-bi/releases/tag/pbip-source-2dc64cd)
- Direct download: [SuperstoreRetail-PBIP-project.zip](https://github.com/0100eng-ahmed/superstore-retail-sales-power-bi/releases/download/pbip-source-2dc64cd/SuperstoreRetail-PBIP-project.zip)
- Asset size: **106,481 bytes**
- SHA-256: `45729f4bf05297f5d763b31e92174677ea74bfe577fd09f8fc93a9e0a11fcb64`
- Automated package workflow run: [GitHub Actions run #3](https://github.com/0100eng-ahmed/superstore-retail-sales-power-bi/actions/runs/51433118591) — **success**.

## Completed checks

| Stage | Status | Evidence |
|---|---|---|
| Repository access and identity | PASS | Owner account has Admin and Push access |
| Safe project branch / review | PASS | Changes reviewed in PR #1; no existing source project overwritten |
| Workbook inventory | PASS | Orders 9,994×20; Return 296×2; People 4×2 |
| Full workbook profiling | PASS | All populated rows inspected; aggregate-only results produced |
| Profile reconciliation | PASS | `validate_profile.py`: 16/16 checks passed |
| Row identity / duplicate check | PASS | Row ID unique; no exact duplicate Orders rows |
| Returned-order referential integrity | PASS | 296 distinct return IDs; no unmatched IDs |
| Product dimension anomaly | DISCLOSED | 32 Product IDs have multiple Product Names; variant key used |
| Ship Date anomaly | DISCLOSED | Mixed 8–10 digit text; not used for duration metrics |
| PBIP/PBIR JSON validation | PASS | 36 JSON/PBIP/PBIR files parsed |
| Semantic model structure | PASS (static) | 7 TMDL tables; 75 unique lineage tags; 6 single-direction relationships |
| Report structure | PASS (static) | 3 pages; 24 visuals; 36 DataFilter interaction definitions |
| Python syntax | PASS | `python -m py_compile scripts/*.py` |
| ZIP packaging / archive integrity | PASS | Release workflow `unzip -t` reported no compressed-data errors |
| Release asset identity | PASS | Name, size, and SHA-256 match the workflow output and GitHub Release asset metadata |

## Runtime checks not performed

The build runtime is Linux and has no Power BI Desktop, Power Query engine, Tabular/DAX runtime, XMLA model connection, or verified PBIX conversion engine. The following must remain **NOT TESTED** until the project is opened in a supported Power BI environment:

- Power Query refresh and actual model load.
- DAX measure execution and TMDL deployment/validation in a live semantic model.
- HTML Content Secure installation, rendering, and sanitizer diagnostics.
- Rendered visual layout, font sizes, clipping, visual performance, and export behavior.
- Actual chart-point selection, multi-selection, clear-selection, cross-filtering, native slicer combinations, and KPI recalculation.
- Separate phone/mobile layout authoring and rendering.
- PBIX generation, reopen, and refresh. A PBIX is not included because the user accepted the PBIP ZIP source format for this release.

## Project architecture checks

The published source contains:

- 7 semantic-model tables, 6 single-direction relationships, and 75 unique lineage tags.
- 3 report pages, 24 visuals, and 36 explicit `DataFilter` interaction definitions.
- Native analytical Power BI charts and native slicers. HTML Content Secure is used only for KPI presentation.
- A separate phone-layout specification in [MOBILE_LAYOUT_SPEC.md](MOBILE_LAYOUT_SPEC.md); it is a design specification, not a completed mobile report.
- No source XLSX, row-level customer table, or raw customer names in the release ZIP.

## Re-run checks

From the extracted project root:

```bash
python scripts/validate_project_static.py
python scripts/validate_profile.py
python -m py_compile scripts/*.py
```

Static validation is not runtime validation. Do not interpret a passing JSON/TMDL inventory check as proof that Power BI Desktop successfully refreshes or renders the report.

## Known data limitations

- Currency is not declared in the workbook; report values are not labelled as USD.
- 32 Product IDs map to multiple Product Names; product variants are handled with a composite key.
- `Ship Date` has inconsistent text encodings and is excluded from shipping-duration analysis.
- Postal Code is treated as text to preserve leading zeros.
- `Location` alone is not a unique geography key; City + State is required.

## Release maintenance

The published project is available on `main` and through the GitHub Release linked above. Future changes can be made as normal follow-up commits and published as a new release. Runtime test results should be added here only after they are actually executed in Power BI Desktop or a supported equivalent.
