# Original source data (local only)

The original uploaded workbook is intentionally excluded from the public repository and release package because it contains customer names and row-level transactions.

The public Power BI demo uses the separate synthetic workbook in `data/synthetic/SuperstoreRetail_Synthetic_Data.xlsx`. The synthetic workbook is generated from `scripts/generate_synthetic_data.py` and preserves the Power Query sheet/column schema, but contains fictional people, orders, products, locations, and transaction values.

To work privately with the original source, keep your own copy outside the repository and set the Power Query text parameter `SourceFilePath` to its full local path. Do not upload or publish the original workbook unless you have the rights and have removed confidential/customer information.
