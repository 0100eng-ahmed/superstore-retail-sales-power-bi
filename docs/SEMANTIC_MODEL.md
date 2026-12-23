# Semantic model — implemented PBIP source

## Grain and table inventory

| Table | Model role | Grain / key | Implemented source | Current status |
|---|---|---|---|---|
| `Orders` | FactSales | One row per source `Row ID` (9,994 lines) | Excel `Orders` sheet | Static model created; refresh not tested |
| `DimOrder` | Order header dimension | One row per `Order ID` (5,009 orders) | Grouped from `Orders` | Header consistency checked in source profiling |
| `DimCustomer` | Customer dimension | One row per `Customer ID` (793 customers) | Grouped from `Orders` | Customer ID to name/segment consistency checked |
| `DimProductVariant` | Product descriptor dimension | One row per `Product Variant Key` | Grouped from `Orders` | Composite key is necessary because 32 Product IDs have multiple Product Names |
| `DimDate` | Date dimension | One row per date; unique `Date` | Generated from min/max `Orders[Order Date]` | Full calendar years; table has `dataCategory: Time`, unique key `Date` |
| `Returns` | Returned-order fact/flag | One row per returned `Order ID` (296 rows) | Excel `Return` sheet | All 296 IDs matched to Orders in source profile |
| `People` | Region lookup | One row per Region (4 regions) | Excel `People` sheet | Region uniqueness checked |

The fact grain is **order line**, not order header. `Orders[Row ID]` is unique (9,994/9,994). `Orders[Order ID]` is intentionally repeated because an order can contain multiple lines. Eight `(Order ID, Product ID)` pairs repeat, so that pair is not used as the fact key.

## Relationships in the current TMDL

All six relationships are active and use `crossFilteringBehavior: oneDirection`. In TMDL, `fromColumn` is the many-side endpoint and `toColumn` is the one-side endpoint; filters flow from the one-side dimension to the many-side table.

| One-side dimension | Many-side table | Relationship endpoint in TMDL | Notes |
|---|---|---|---|
| `DimDate[Date]` | `DimOrder[Order Date]` | `DimOrder[Order Date]` → `DimDate[Date]` | Active order-date relationship |
| `DimCustomer[Customer ID]` | `DimOrder[Customer ID]` | `DimOrder[Customer ID]` → `DimCustomer[Customer ID]` | Customer filtering reaches order lines via DimOrder |
| `People[Region]` | `DimOrder[Region]` | `DimOrder[Region]` → `People[Region]` | Four unique region owners |
| `DimOrder[Order ID]` | `Orders[Order ID]` | `Orders[Order ID]` → `DimOrder[Order ID]` | Order header filters line fact |
| `DimOrder[Order ID]` | `Returns[Order ID]` | `Returns[Order ID]` → `DimOrder[Order ID]` | Returned IDs are unique in Returns and match DimOrder |
| `DimProductVariant[Product Variant Key]` | `Orders[Product Variant Key]` | `Orders[Product Variant Key]` → `DimProductVariant[Product Variant Key]` | Provisional composite product descriptor |

No bidirectional or many-to-many relationship is created. `Orders` and `Returns` are not directly related to each other; both connect to `DimOrder`.

## Date strategy

- `DimDate` is generated in Power Query from January 1 of the minimum order year through December 31 of the maximum order year.
- In TMDL, `DimDate` has `dataCategory: Time`; its `Date` column is `dateTime` and marked `isKey`.
- Month is sorted by Month Number; Year-Month is sorted by numeric YearMonthSort.
- The active reporting date is `DimDate[Date]` → `DimOrder[Order Date]`.
- Prior-year measures use classic `SAMEPERIODLASTYEAR` and therefore require date-table metadata to load correctly. Confirm the date-table status in Desktop after first open.
- `Ship Date` remains text. No shipping-time measures or Ship Date relationship are created.

Microsoft's date-table guidance requires a continuous, unique, nonblank date column spanning complete years for classic time intelligence; the generated calendar meets those structural design rules by construction, but the model still needs a Desktop refresh test. See [Microsoft date-table guidance](https://learn.microsoft.com/en-us/power-bi/guidance/model-date-tables) and [TMDL/time-intelligence guidance](https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-time-intelligence).

## Filter-context behavior for returns

`Returns` has only order ID and a Returned status. Product selections do not naturally filter the order header table; they filter `Orders` through `DimProductVariant`. The `[Returned Orders]` measure projects the currently visible `Orders[Order ID]` set into `Returns[Order ID]` via `TREATAS`. This design is intended to make the returned-order numerator respond to product, customer, date, region, segment, and ship-mode filters. It must be verified with actual Desktop tests before the return KPI is accepted for production.

## Cleaning and transformation decisions

- `Order Date`: converted from Excel date/datetime/serial values to a date.
- `Ship Date`: retained as text pending a verified source format.
- `Postal Code`: converted to text; digit-only values shorter than five characters are left-padded with zeroes.
- `Location`: split into `Country` and `City`; keep `State` as the state identity. Do not use Location alone as a state/city key.
- Product descriptor: `Product Variant Key = Product ID & "|" & Product Name`. This does not repair the source mapping conflict; it avoids pretending that Product ID alone uniquely identifies one product name.
- Negative Profit and unusual records are preserved.
- Currency symbol/code is omitted until the source owner confirms the currency.

## Query architecture

`SourceFilePath` is a blank text parameter in source control; users set it to the local workbook path in Power Query before refresh. `SourceWorkbook` is a shared Power Query expression used by `Orders`, `Returns`, and `People`. Derived dimensions (`DimOrder`, `DimCustomer`, `DimProductVariant`, `DimDate`) reference the cleaned `Orders` query.

The model's seven tables are defined in `SuperstoreRetail.SemanticModel/definition/tables/*.tmdl`. The M query copies are in `power-query/`; the production model partitions are embedded in the TMDL table definitions.

## Model acceptance still outstanding

Static checks confirm table/column references, unique declared lineage tags, six relationship endpoint references to declared keys, and the intended single-direction relationship metadata. They do not prove Tabular engine parsing, cardinality after Power Query refresh, active status in Desktop, relationship propagation, or DAX execution. Those remain NOT TESTED.
