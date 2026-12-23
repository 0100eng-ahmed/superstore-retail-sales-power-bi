// Power Query M — source query for the Return sheet. Name the resulting model table Returns.
let
    Source = Excel.Workbook(File.Contents(SourceFilePath), null, true),
    ReturnSheet = Source{[Item = "Return", Kind = "Sheet"]}[Data],
    PromotedHeaders = Table.PromoteHeaders(ReturnSheet, [PromoteAllScalars = true]),
    SetTypes = Table.TransformColumnTypes(
        PromotedHeaders,
        {{"Returned", type text}, {"Order ID", type text}},
        "en-US"
    ),
    TrimText = Table.TransformColumns(
        SetTypes,
        {
            {"Returned", each if _ = null then null else Text.Trim(_), type text},
            {"Order ID", each if _ = null then null else Text.Trim(_), type text}
        }
    )
in
    TrimText
