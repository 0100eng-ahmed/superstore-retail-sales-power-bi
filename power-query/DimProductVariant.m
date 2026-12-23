// Power Query M reference for the DimProductVariant partition embedded in
// SuperstoreRetail.SemanticModel/definition/tables/DimProductVariant.tmdl.
// This is a derived dimension over the Orders query and does not read Excel directly.
let
    Source = Orders,
    Grouped = Table.Group(Source, {"Product Variant Key"}, {
        {"Product ID", each List.Single(List.Distinct([Product ID])), type text},
        {"Product Name", each List.Single(List.Distinct([Product Name])), type text},
        {"Category", each List.Single(List.Distinct([Category])), type text},
        {"Sub-Category", each List.Single(List.Distinct([#"Sub-Category"])), type text}
    })
in
    Grouped
