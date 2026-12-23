# Dataset profile

**Source:** `1- Raw Data - Business Data Set(2).xlsx` (local user-provided workbook).  
**Profiling scope:** Full used ranges across all three sheets.  
**Method:** Read the workbook's OOXML worksheet data and inspect every populated row; no row-level customer data is published in this repository.

## Workbook inventory

| Sheet | Data rows | Columns | Observed grain |
|---|---:|---:|---|
| `Orders` | 9,994 | 20 | One order-line transaction per row; `Row ID` is unique in this file |
| `Return` | 296 | 2 | One returned order ID per row |
| `People` | 4 | 2 | One person assigned to each of four regions |

## Orders column inventory

| Column | Nonblank | Distinct | Observed type / notes |
|---|---:|---:|---|
| Row ID | 9,994 | 9,994 | Integer; verified unique candidate row key |
| Order ID | 9,994 | 5,009 | Text; repeats across order lines |
| Order Date | 9,994 | 1,237 | Excel date serial values; 2014-01-03 to 2017-12-30 |
| Ship Date | 9,994 | 1,334 | Text digits, length 8–10; reliable date interpretation unresolved |
| Ship Mode | 9,994 | 4 | Standard Class, Second Class, First Class, Same Day |
| Customer ID | 9,994 | 793 | Text; maps consistently to one customer name and segment |
| Customer Name | 9,994 | 793 | Text; personal names; do not publish row-level values |
| Segment | 9,994 | 3 | Consumer, Corporate, Home Office |
| Location | 9,994 | 531 | Text in `Country,City` style; not unique to a state on its own |
| State | 9,994 | 49 | Text |
| Postal Code | 9,994 | 631 | Mixed integer/text: 9,983 integers and 11 text values |
| Region | 9,994 | 4 | West, East, Central, South |
| Product ID | 9,994 | 1,862 | Text; not a reliable unique product descriptor in this file |
| Category | 9,994 | 3 | Furniture, Office Supplies, Technology |
| Sub-Category | 9,994 | 17 | Text |
| Product Name | 9,994 | 1,850 | Text; product-ID mapping has conflicts |
| Sales | 9,994 | 6,144 | Numeric; 0.444 to 22,638.48 |
| Quantity | 9,994 | 14 | Integer; 1 to 14 |
| Discount | 9,994 | 12 | Numeric fraction; 0 to 0.8 |
| Profit | 9,994 | 7,545 | Numeric; -6,599.978 to 8,399.976 |

All populated columns in these sheets were nonblank in the inspected workbook. This does not mean that all fields are analytically valid; see the unresolved issues below.

## Verified aggregate metrics

| Metric | Value |
|---|---:|
| Sales | 2,297,200.86 |
| Profit | 286,397.02 |
| Profit / Sales | 12.47% |
| Quantity | 37,873 |
| Distinct orders | 5,009 |
| Distinct customers | 793 |
| Distinct product IDs | 1,862 |
| Distinct product names | 1,850 |
| Return rows / distinct return orders | 296 |
| Return orders matched to Orders | 296 |
| Return order rate (296 / 5,009) | 5.91% |

The workbook does not state an ISO currency code or currency symbol. Amounts are reported as source numeric units; do not display `$` or `USD` until confirmed.

## Sales and profit by year

| Order year | Sales | Profit | Order lines |
|---:|---:|---:|---:|
| 2014 | 484,247.50 | 49,543.97 | 1,993 |
| 2015 | 470,532.51 | 61,618.60 | 2,102 |
| 2016 | 609,205.60 | 81,795.17 | 2,587 |
| 2017 | 733,215.26 | 93,439.27 | 3,312 |

## Sales and profit by category

| Category | Sales | Profit | Order lines |
|---|---:|---:|---:|
| Technology | 836,154.03 | 145,454.95 | 1,847 |
| Furniture | 741,999.80 | 18,451.27 | 2,121 |
| Office Supplies | 719,047.03 | 122,490.80 | 6,026 |

## Selected verified patterns

- West has the highest regional sales (725,457.82); South has the lowest (391,721.91).
- Technology has the largest category-level sales and profit totals.
- The Tables (-17,725.48), Bookcases (-3,472.56), and Supplies (-1,189.10) sub-categories have negative total profit in this extract.
- There are 1,871 order lines with negative profit. These are not removed; losses can be legitimate transaction outcomes.
- The 296 unique order IDs in `Return` all match an order in `Orders`.

## Key tests

- `Row ID`: 9,994 values, 9,994 distinct, no nulls.
- Full-row duplicates in `Orders`: 0.
- `(Order ID, Product ID)` pairs: 8 duplicates; this composite is not a verified line key.
- `Customer ID` → `Customer Name` and `Segment`: one-to-one in this extract.
- `Order ID` → customer, order date, ship mode, segment, region, state, and postal code: each order has one value for each tested order-header attribute.
- `Product ID` → `Product Name`: 32 Product IDs map to more than one name; `Product Name` → `Product ID` also has 16 one-to-many cases.
- `Location` → `State`: 57 location strings occur across more than one state; use city plus state, not `Location` by itself, as a geographic label/key.
- `Return[Order ID]`: 296 distinct, all matched to `Orders[Order ID]`.

## Interpretation boundary

These metrics are calculated from the uploaded workbook, not from an external benchmark. They describe this extract only. Do not infer a currency, shipping duration, causal driver, target, or business policy that is not encoded in the source.
