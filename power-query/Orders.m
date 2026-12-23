// Power Query M reference for the Orders partition embedded in
// SuperstoreRetail.SemanticModel/definition/tables/Orders.tmdl.
// Create a text parameter named SourceFilePath with the full local workbook path.
// This script is kept aligned with the PBIP partition, including the derived
// Country, City, and Product Variant Key columns consumed by the semantic model.
let
    Source = Excel.Workbook(File.Contents(SourceFilePath), null, true),
    OrdersSheet = Source{[Item = "Orders", Kind = "Sheet"]}[Data],
    PromotedHeaders = Table.PromoteHeaders(OrdersSheet, [PromoteAllScalars = true]),
    NormalizeOrderDate = Table.TransformColumns(
        PromotedHeaders,
        {{
            "Order Date",
            each
                if _ = null then null
                else if Value.Is(_, type date) then Date.From(_)
                else if Value.Is(_, type datetime) then Date.From(_)
                else if Value.Is(_, type number) then Date.AddDays(#date(1899, 12, 30), Number.RoundDown(Number.From(_), 0))
                else Date.FromText(Text.From(_), [Culture = "en-US"]),
            type date
        }}
    ),
    SetTypes = Table.TransformColumnTypes(
        NormalizeOrderDate,
        {
            {"Row ID", Int64.Type},
            {"Order ID", type text},
            {"Ship Date", type text},
            {"Ship Mode", type text},
            {"Customer ID", type text},
            {"Customer Name", type text},
            {"Segment", type text},
            {"Location", type text},
            {"State", type text},
            {"Postal Code", type text},
            {"Region", type text},
            {"Product ID", type text},
            {"Category", type text},
            {"Sub-Category", type text},
            {"Product Name", type text},
            {"Sales", type number},
            {"Quantity", Int64.Type},
            {"Discount", Percentage.Type},
            {"Profit", type number}
        },
        "en-US"
    ),
    TrimText = Table.TransformColumns(
        SetTypes,
        {
            {"Order ID", each if _ = null then null else Text.Trim(_), type text},
            {"Ship Date", each if _ = null then null else Text.Trim(_), type text},
            {"Ship Mode", each if _ = null then null else Text.Trim(_), type text},
            {"Customer ID", each if _ = null then null else Text.Trim(_), type text},
            {"Customer Name", each if _ = null then null else Text.Trim(_), type text},
            {"Segment", each if _ = null then null else Text.Trim(_), type text},
            {"Location", each if _ = null then null else Text.Trim(_), type text},
            {"State", each if _ = null then null else Text.Trim(_), type text},
            {"Postal Code", each if _ = null then null else Text.Trim(_), type text},
            {"Region", each if _ = null then null else Text.Trim(_), type text},
            {"Product ID", each if _ = null then null else Text.Trim(_), type text},
            {"Category", each if _ = null then null else Text.Trim(_), type text},
            {"Sub-Category", each if _ = null then null else Text.Trim(_), type text},
            {"Product Name", each if _ = null then null else Text.Trim(_), type text}
        }
    ),
    NormalizePostalCode = Table.TransformColumns(
        TrimText,
        {{"Postal Code", each
            if _ = null then null
            else if Text.Length(Text.Trim(_)) = 0 then null
            else if Text.Length(Text.Trim(_)) < 5 and Text.Remove(Text.Trim(_), Text.ToList("0123456789")) = "" then Text.PadStart(Text.Trim(_), 5, "0")
            else Text.Trim(_), type text}}
    ),
    AddCountry = Table.AddColumn(
        NormalizePostalCode,
        "Country",
        each try Text.Trim(Text.BeforeDelimiter([Location], ",")) otherwise null,
        type text
    ),
    AddCity = Table.AddColumn(
        AddCountry,
        "City",
        each try Text.Trim(Text.AfterDelimiter([Location], ",")) otherwise null,
        type text
    ),
    AddProductVariantKey = Table.AddColumn(
        AddCity,
        "Product Variant Key",
        each Text.Combine({[Product ID], [Product Name]}, "|"),
        type text
    )
in
    AddProductVariantKey
