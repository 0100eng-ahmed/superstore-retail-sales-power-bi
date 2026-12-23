// Power Query M — source query for the Orders sheet.
// Create a text parameter named SourceFilePath with the full local workbook path.
let
    Source = Excel.Workbook(File.Contents(SourceFilePath), null, true),
    OrdersSheet = Source{[Item = "Orders", Kind = "Sheet"]}[Data],
    PromotedHeaders = Table.PromoteHeaders(OrdersSheet, [PromoteAllScalars = true]),
    NormalizeOrderDate = Table.TransformColumns(
        PromotedHeaders,
        {
            {
                "Order Date",
                each
                    if _ = null then null
                    else if Value.Is(_, type date) then Date.From(_)
                    else if Value.Is(_, type datetime) then Date.From(_)
                    else if Value.Is(_, type number) then Date.AddDays(#date(1899, 12, 30), Number.From(_))
                    else Date.FromText(Text.From(_), [Culture = "en-US"]),
                type date
            }
        }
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
        {{"Postal Code", each if _ = null then null else Text.PadStart(Text.From(_), 5, "0"), type text}}
    ),
    AddProductVariantKey = Table.AddColumn(
        NormalizePostalCode,
        "Product Variant Key",
        each [Product ID] & "|" & [Product Name],
        type text
    )

    // IMPORTANT: Ship Date is intentionally preserved as text. The raw column has 8–10 digit
    // strings and no validated common parsing rule. Do not enable a Ship Date relationship or
    // calculate shipping duration until a correct source format is established.
in
    AddProductVariantKey
