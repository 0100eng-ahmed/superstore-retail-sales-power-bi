# Data quality, risks, and cleaning plan

## Findings and severity

| Finding | Severity | Evidence | Treatment |
|---|---|---|---|
| `Ship Date` is not reliably parseable | Critical for shipping-time analysis | 9,994 text values; lengths are 8, 9, or 10 digits; no uniform validated date rule | Preserve as raw text. Do not calculate delivery days, late-shipment rate, or ship-date trends until the source is corrected or a verified mapping is supplied. |
| Product ID maps to multiple product names | High | 32 Product IDs have more than one Product Name | Do not use Product ID alone as the unique side of a product dimension. Keep the source pair and use a documented composite `Product Variant Key` only as a provisional reporting grain; raise the ID conflict for business confirmation. |
| Postal Code has mixed storage types | Medium | 9,983 numeric values and 11 text values, including a leading-zero ZIP | Convert to text, trim, and standardize five-digit ZIP codes with left padding. Preserve the original raw value in staging. |
| Location alone is not unique to a state | Medium | 57 Location values map to multiple State values | Parse Country and City separately and pair City with State for geography. Do not use Location as a standalone key. |
| Duplicate Order ID + Product ID pairs | Medium | 8 repeated pairs | Preserve all rows. `Row ID` is the verified line-level key; the pair is not a unique grain. Investigate if downstream product-line reconciliation requires a different key. |
| Currency code is absent | Medium | Numeric Sales / Profit columns have no declared currency metadata | Display neutral numeric formatting until the source owner confirms currency. |
| Negative profit records | Informational | 1,871 lines have negative Profit; Sales are positive on all lines | Keep them. They represent loss-making rows unless a business rule says otherwise; analyze their drivers rather than delete them. |

## Confirmed clean checks

- No blank cells observed in the populated data rows of `Orders`, `Return`, or `People`.
- `Row ID` is unique across all 9,994 order lines.
- No exact duplicate `Orders` rows.
- All 296 return order IDs are unique and match an order ID in `Orders`.
- Each `Customer ID` maps consistently to one customer name and one segment in this extract.
- Each `Order ID` maps consistently to one tested header attribute (customer, order date, ship mode, segment, region, state, postal code).
- The `People` sheet contains one person for each of the four region values.

## Reproducible cleaning plan

1. Keep the workbook untouched in a local raw-data folder; never edit it in place.
2. Promote the existing headers and apply explicit column types in Power Query.
3. Convert `Order Date` from Excel serial/date representation to a true date.
4. Preserve `Ship Date` in a raw text column. Only parse it after a correct format is verified against source documentation or a trusted replacement extract.
5. Convert `Postal Code` to text and left-pad numeric ZIP values to five characters. Retain a raw/staging copy for audit.
6. Trim text fields without changing category labels or removing unusual rows.
7. Add `Product Variant Key = Product ID & "|" & Product Name` for a provisional unique descriptor. Keep Product ID unchanged and document the mapping conflicts.
8. Test key uniqueness and referential integrity after each transformation.
9. Keep all negative-profit and high-discount observations unless a documented business rule states otherwise.
10. Record before/after row counts and refresh-time diagnostics in the final Power BI validation report.

No row has been deleted or changed in the source workbook.
