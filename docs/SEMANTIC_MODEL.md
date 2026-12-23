# Semantic model proposal

## Verified grain

`Orders` is a transaction-line fact candidate with one row per `Row ID` (9,994 distinct values). `Order ID` repeats across lines (5,009 distinct orders), so it is not the line-grain key. `Return` is an order-level fact/flag table (296 unique returned order IDs). `People` is a four-row region assignment lookup.

## Proposed tables

| Table | Role | Grain / key | Readiness |
|---|---|---|---|
| Orders | FactSales | One source row per `Row ID` | READY for line-level additive Sales, Profit, Quantity after typing and validation |
| Returns | FactReturns | One row per returned `Order ID` | READY as order-level return flag; 296 keys matched |
| DimOrder | Dimension / bridge | One row per `Order ID`; order-header attributes | READY; order-header consistency tested |
| DimDate | Date dimension | One row per calendar date | CONDITIONAL on Order Date conversion and Date Table marking |
| DimCustomer | Dimension | One row per `Customer ID` | READY; customer ID/name/segment mappings consistent |
| People (rename to DimRegion if approved) | Dimension | One row per Region | READY; one person per region |
| DimProductVariant | Dimension | One row per unique `(Product ID, Product Name)` pair | CONDITIONAL; safe composite key but 32 Product ID conflicts need disclosure |
| Ship Date / shipping duration | Not modelled yet | Source text not validated | UNSUPPORTED pending source correction |
| Geography dimension | Optional | City + State (and optionally normalized ZIP) | CONDITIONAL; `Location` alone is not unique to state |

## Proposed relationships

Use one-to-many, single-direction filtering from dimensions toward the order header and facts. Confirm column data types and uniqueness in Power BI before creating relationships.

| One side | Many side | Active | Filter direction | Notes |
|---|---|---|---|---|
| DimDate[Date] | DimOrder[Order Date] | Yes | Single | Active order-date relationship |
| DimCustomer[Customer ID] | DimOrder[Customer ID] | Yes | Single | Customer table filters orders |
| People[Region] | DimOrder[Region] | Yes | Single | Four-row region/owner lookup |
| DimOrder[Order ID] | Orders[Order ID] | Yes | Single | Header-to-line relationship |
| DimOrder[Order ID] | Returns[Order ID] | Yes | Single | Header-to-return relationship |
| DimProductVariant[Product Variant Key] | Orders[Product Variant Key] | Yes | Single | Uses the composite descriptor; Product ID alone is not unique to Product Name |

No many-to-many or bidirectional relationships are proposed. Do not create a direct Returns-to-Orders relationship in addition to the DimOrder relationships.

## Calculated tables

Create `DimOrder`, `DimCustomer`, `DimProductVariant`, and `DimDate` only after the Power Query outputs exist. Ready-to-review DAX table expressions are in `../dax/ModelTables.dax`.

## Date strategy

- Use `Order Date` as the active reporting date.
- Convert its Excel serials to a true date and verify the observed range (2014-01-03 to 2017-12-30).
- Mark `DimDate[Date]` as the model date table.
- Sort month labels by month number and year-month labels by a numeric `YYYYMM` sort key.
- Do not create a Ship Date role-playing relationship until `Ship Date` is cleaned and verified. Do not invent a fiscal year boundary.

## Filter-context note for returns

The source `Returns` table contains Order ID only. A product filter reaches `Orders` through `DimProductVariant`, but it does not naturally filter `Returns`. The proposed `[Returned Orders]` measure uses `TREATAS(VALUES(Orders[Order ID]), Returns[Order ID])` so the numerator reflects the currently visible order set, including product selections. Test this with product, customer, region, and date filters in Power BI before treating the return-rate KPI as production-ready.

## Unresolved design decisions

- Confirm the amount currency before applying a currency format.
- Confirm `Ship Date` source format or provide a clean source export.
- Confirm whether Product ID conflicts are source errors or intentional variants.
- Confirm whether City/State/ZIP geography is required in the first release.
