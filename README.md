# Superstore Retail Sales — Power BI Analytics

An end-to-end Power BI analytics project based on the supplied U.S. retail Superstore workbook. This repository is built around verified source data, a documented semantic model, validated DAX, and an executive dashboard with genuine Power BI interactions.

> **Current status: PARTIAL — PBIX RELEASE GATE NOT PASSED.** The repository has been bootstrapped and the source workbook profiled. A real `.pbix` has not been generated or tested. The current build runtime does not include Power BI Desktop or a verified PBIX conversion route. No placeholder artifact will be renamed to `.pbix`.

## Verified dataset overview

| Sheet | Rows | Columns | Grain |
|---|---:|---:|---|
| Orders | 9,994 | 20 | Order-line transactions |
| Return | 296 | 2 | Returned order IDs |
| People | 4 | 2 | Region-to-person mapping |

Source totals: **2,297,200.86 Sales**, **286,397.02 Profit**, **37,873 units**, **5,009 distinct orders**, **793 customers**, and **296 returned orders**. Order dates range from **2014-01-03 to 2017-12-30**. Currency is not declared in the workbook and will not be labelled USD without confirmation.

## Scope

- Reproducible Power Query transformations with raw data preserved.
- Full data profiling, quality log, grain/key validation, and semantic model design.
- DAX measure library and filter-context validation plan.
- Executive Power BI dashboard with genuine native-chart cross-filtering and native slicers.
- HTML Content for custom presentation components where verified.
- Separate desktop and mobile layouts, refresh/reopen QA, and PBIX release publishing.

## Important data-quality gates

- `Ship Date` is text with 8–10 digit strings; no reliable common date parse has been verified. Shipping-duration measures are blocked.
- 32 Product IDs map to multiple Product Names. Product ID alone is not a safe unique product key.
- Postal Code has mixed numeric/text storage; convert to text and preserve leading zeroes.
- `Location` alone maps to more than one state in 57 cases; use City + State for geographic identity.
- 296 return IDs are unique and all match Orders.

## Privacy

The raw workbook is intentionally excluded from Git because it contains customer names and row-level transaction records. Store it locally under `data/raw/`; do not publish it without confirming redistribution rights.

## Project artifacts

The implementation branch will contain the data profile, data-quality report, model design, dashboard specification, Power Query M, DAX definitions, aggregate-only findings, and validation log. The default branch will be updated through a reviewed change set.

## Release rule

A PBIX link will be added only after a real Power BI `.pbix` is generated, reopened, validated, uploaded, and its direct download verified. PBIP, source code, JSON, or a ZIP are not substitutes for that deliverable.
