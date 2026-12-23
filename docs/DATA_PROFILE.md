# Synthetic dataset profile

**Workbook:** `data/synthetic/SuperstoreRetail_Synthetic_Data.xlsx`  
**Dataset type:** fully synthetic demo data. All identities, orders, geography labels, product labels, managers, and transaction values are fictional.  
**Purpose:** provide a complete workbook that matches the Power BI query schema; this data is not copied from or representative of the original workbook.

## Workbook inventory

| Sheet | Rows | Columns | Grain / role |
|---|---:|---:|---|
| `Orders` | 9,994 | 20 | Synthetic order-line transactions |
| `Return` | 296 | 2 | Synthetic returned-order IDs |
| `People` | 4 | 2 | Synthetic region-manager map |

The `Orders` headers match the model contract: `Row ID`, `Order ID`, `Order Date`, `Ship Date`, `Ship Mode`, `Customer ID`, `Customer Name`, `Segment`, `Location`, `State`, `Postal Code`, `Region`, `Product ID`, `Category`, `Sub-Category`, `Product Name`, `Sales`, `Quantity`, `Discount`, and `Profit`.

## Synthetic aggregate snapshot

| Metric | Synthetic value |
|---|---:|
| Sales | 2,130,293.92 |
| Profit | 274,162.99 |
| Profit margin | 12.87% |
| Quantity | 64,862 |
| Distinct orders | 5,009 |
| Customers | 793 |
| Products | 500 |
| Returned orders | 296 |
| Return-order rate | 5.91% |
| Order date range | 2014-01-01 to 2017-12-31 |

No currency code is declared, so the project uses neutral numeric labels. These figures describe only the demo workbook and must not be attributed to the original upload or any real business.

## Data quality properties

- 9,994 unique, nonblank row identifiers and no exact duplicate order rows.
- All 296 return-order IDs match a synthetic order.
- Product IDs have one-to-one synthetic product names.
- Ship Date is consistently represented as ISO `YYYY-MM-DD` text in the synthetic workbook.
- Postal codes, state codes, and location labels are generated placeholders, not real geography.
- The profiler writes aggregate-only results and does not emit customer names or row-level transaction records.

See [DATA_QUALITY.md](DATA_QUALITY.md) for the intended limitations and [VALIDATION_STATUS.md](VALIDATION_STATUS.md) for what was and was not tested.
