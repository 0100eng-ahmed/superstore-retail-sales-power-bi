# Semantic model — PBIP source with synthetic demo data

## Data source and grain

The public project refreshes from `data/synthetic/SuperstoreRetail_Synthetic_Data.xlsx`. The synthetic workbook preserves the original query's table/field contract but uses fictional identifiers, names, locations, product labels, and transaction values. It is not the original uploaded data.

| Table | Model role | Grain / key | Source |
|---|---|---|---|
| `Orders` | FactSales | One row per synthetic `Row ID` (9,994 lines) | `Orders` sheet |
| `DimOrder` | Order header dimension | One row per `Order ID` (5,009 orders) | Grouped from Orders |
| `DimCustomer` | Customer dimension | One row per `Customer ID` (793 fictional customers) | Grouped from Orders |
| `DimProductVariant` | Product descriptor dimension | One row per `Product Variant Key` (500 synthetic products) | Grouped from Orders |
| `DimDate` | Date dimension | One row per date; unique Date | Generated from Orders[Order Date] |
| `Returns` | Returned-order fact/flag | One row per returned Order ID (296 rows) | `Return` sheet |
| `People` | Region lookup | One row per Region (4 regions) | `People` sheet |

The fact grain is order line. `Orders[Row ID]` is unique. `Orders[Order ID]` repeats because one synthetic order may contain multiple product lines.

## Relationships

The current TMDL defines six active, single-direction relationships. Filters flow from dimensions to the fact/order tables. `Orders` and `Returns` are not directly related; both connect to `DimOrder`.

**TMDL compatibility note:** Do not place triple-slash (`///`) description annotations immediately above relationship declarations. TMDL turns those annotations into a `description` property, which `SingleColumnRelationship` does not support and which prevents this PBIP from loading. The package build strips these annotations from `relationships.tmdl`; the relationship intent is documented in this file instead.

| One-side dimension | Many-side table | Relationship |
|---|---|---|
| `DimDate[Date]` | `DimOrder[Order Date]` | Order-date relationship |
| `DimCustomer[Customer ID]` | `DimOrder[Customer ID]` | Customer filter path |
| `People[Region]` | `DimOrder[Region]` | Region mapping |
| `DimOrder[Order ID]` | `Orders[Order ID]` | Header to line fact |
| `DimOrder[Order ID]` | `Returns[Order ID]` | Returned-order flag |
| `DimProductVariant[Product Variant Key]` | `Orders[Product Variant Key]` | Product descriptor |

The project retains the product-variant composite key even though product IDs and names are one-to-one in this synthetic sample, so the model remains compatible with the original schema. Runtime relationship behavior still requires validation in Power BI Desktop.

## Source path

The text parameter `SourceFilePath` must be set to the full path of the extracted synthetic workbook on the local machine. The path is not hard-coded because extracted folders differ between users. The `SourceWorkbook` expression displays a clear error when the parameter is blank.

## Filter-context behavior

Native Power BI visuals and report interaction metadata are used for chart selection and slicers. The `Returns` table is related through `DimOrder`; the returned-order measure uses `TREATAS` to project currently visible Orders IDs into Returns. Confirm this behavior with real click/filter tests in Power BI Desktop before treating the dashboard as production-ready.

## Runtime boundary

The TMDL inventory, relationships, and report JSON are statically inspected. This does not prove the model refreshes, DAX measures execute, or visuals render correctly. Those checks remain outstanding in Power BI Desktop.
