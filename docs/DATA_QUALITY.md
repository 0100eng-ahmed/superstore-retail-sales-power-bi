# Synthetic data quality and limitations

## Important data disclosure

The public workbook is entirely synthetic. It is generated independently from a deterministic seed and does not contain the original customer names, IDs, products, geographies, orders, or transaction values. It is a schema-compatible demo dataset, not an anonymized or reconstructed copy of the source.

## Verified checks on the synthetic workbook

| Check | Result |
|---|---:|
| Orders | 9,994 rows × 20 columns |
| Unique Row IDs | 9,994 |
| Exact duplicate order rows | 0 |
| Distinct orders | 5,009 |
| Synthetic customers | 793 |
| Synthetic products | 500 |
| Return rows | 296 |
| Unmatched return IDs | 0 |
| Product IDs mapped to multiple names | 0 |
| Blank cells in populated data rows | 0 |
| Ship Date text length | 10 characters (ISO date text) |

## Modeling notes

- The `Orders` table remains at order-line grain. Row ID is the line identifier; Order ID repeats across lines.
- Product ID maps one-to-one to a product name in this generated sample. The model's composite product-variant key remains compatible.
- Ship Date is stored as ISO date text; the report does not need to infer a format from inconsistent raw source values.
- City/state/postal labels are fictional and must not be used for real-world mapping or address analysis.
- Sales and Profit are synthetic numbers. No currency code is declared.
- Negative-profit order lines are deliberately retained as generated sample outcomes, not evidence of real losses.

## Use boundary

Use the workbook to open the PBIP project, refresh the model, test filters, and demonstrate report behavior. Do not use its totals for real commercial decisions, benchmarking, or claims about the original data.

The original workbook remains local-only. If you use it privately, point `SourceFilePath` to your local copy and keep any customer-level outputs out of public commits and releases.
