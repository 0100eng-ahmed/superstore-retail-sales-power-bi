// Power Query M — source query for the People sheet. The table is a four-row region lookup.
let
    Source = Excel.Workbook(File.Contents(SourceFilePath), null, true),
    PeopleSheet = Source{[Item = "People", Kind = "Sheet"]}[Data],
    PromotedHeaders = Table.PromoteHeaders(PeopleSheet, [PromoteAllScalars = true]),
    SetTypes = Table.TransformColumnTypes(
        PromotedHeaders,
        {{"Person", type text}, {"Region", type text}},
        "en-US"
    ),
    TrimText = Table.TransformColumns(
        SetTypes,
        {
            {"Person", each if _ = null then null else Text.Trim(_), type text},
            {"Region", each if _ = null then null else Text.Trim(_), type text}
        }
    )
in
    TrimText
