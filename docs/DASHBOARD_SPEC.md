# Dashboard design and interaction specification — implemented PBIR source

## Design system

- Canvas: 1280 × 720, clean light analytical canvas (`#F3F6FA`) with pale blue-grey wallpaper (`#E9EFF5`).
- Palette: navy/blue primary, teal positive accent, warm red for return-rate emphasis, neutral borders and white surfaces.
- Cards: readable, compact values with subtle borders and consistent padding. Currency labels are omitted because the source does not identify a currency.
- Charts: native Power BI bar, column, and line visuals to retain genuine data-point selection and Power BI cross-filter behavior.
- Slicers: native dropdown slicers; HTML pills are not used as fake filter controls.
- HTML Content Secure: one executive KPI strip only; it is a presentation target, not an analytical mark-selection source.

## Implemented report pages

### 1. Executive Overview — 9 visuals

**Purpose:** leadership view of overall retail performance.

**KPI strip (HTML Content Secure):** Total Sales, Total Profit, Profit Margin, Order Count, Customer Count, Return Rate.

**Native charts:** Sales Trend by Year (line), Sales by Category (column), Profit by Region (bar), Sales by Segment (bar).

**Native slicers:** Order Year, Region, Segment, Category.

**Filter source behavior:** every native chart is set as a `DataFilter` source to the other relevant native charts and the HTML KPI strip. The KPI strip recalculates under the chart selection and slicer filter context.

### 2. Product Performance — 7 visuals

**Purpose:** compare sub-category sales/profit and inspect product variants.

**Native charts:** Sales by Sub-Category (bar), Profit by Sub-Category (bar).

**Native table:** Product Name, Product ID, Category, Sub-Category, Total Sales, Total Profit, Quantity Sold.

**Native slicers:** Order Year, Region, Segment, Category.

Product drill level uses `DimProductVariant` and the composite `Product Variant Key`; Product ID alone is not assumed unique to a Product Name.

### 3. Regional & Returns — 8 visuals

**Purpose:** monitor returns and available shipping-mode mix without inventing shipping durations.

**Multi-value native KPI card:** Return Rate, Returned Orders, Order Count, Total Sales, Profit Margin (five measures in one card visual).

**Native charts:** Returned Orders by Region (bar), Orders by Ship Mode (column), Returned Orders Trend (line), Returned Orders by Segment (bar).

**Native slicers:** Region, Order Year, Ship Mode.

`Ship Date` is not used because it is not reliably parseable from the supplied workbook.

## Visual and interaction inventory

| Page | Native chart sources | Other visuals | Explicit DataFilter interactions |
|---|---:|---:|---:|
| Executive Overview | 4 | 1 HTML KPI strip + 4 slicers | 16 |
| Product Performance | 2 | 1 product table + 4 slicers | 4 |
| Regional & Returns | 4 | 1 multi-value KPI card + 3 slicers | 16 |
| **Total** | **10** | **14** | **36** |

The PBIR pages include explicit `visualInteractions` entries with `type: DataFilter` for the analytic chart sources and their intended target visuals. The Regional & Returns KPI card is one multi-value `cardVisual` with five measure projections, avoiding five redundant single-value cards. Native slicers are connected through the semantic model. These are authored interaction rules, not proof that Desktop applied them correctly after loading; runtime testing is still required.

## HTML Content Secure design

- The HTML Content visual is **Secure** by Daniel Marsh-Patrick, with the published visual identifier `htmlContent443BE3AD55E043BF878BED274D3A6865`.
- It binds the `Orders[HTML Executive KPI Strip]` measure in the visual's `content` role.
- It has no `sampling`/Context column and does not pretend to create per-chart mark selection. Its KPI values respond to filter context received from native charts/slicers.
- HTML Content Secure sanitizes HTML/CSS, removes event-handler attributes and external resource loading, and does not permit script-based interaction. The measure uses inline HTML/CSS and a system font stack only.
- If the Secure sanitizer removes an essential style, use the visual's Diagnostics/Sanitizer output and fix the smallest incompatible styling rule; do not switch to arbitrary JavaScript click handlers.

Official references:
- [HTML Content PBIR implementation guide](https://html-content.com/docs/pbir-guide)
- [HTML Content data roles](https://html-content.com/docs/data-roles)
- [HTML Content interactivity](https://html-content.com/docs/interactivity)
- [HTML Content Secure sanitization](https://html-content.com/docs/sanitization)
- [HTML Content visual editions](https://html-content.com/docs/visual-editions)

## Required interaction tests in Power BI Desktop

| Source | Expected target behavior | Clear-selection behavior | Status |
|---|---|---|---|
| Executive Sales Trend | Sales by Category, Profit by Region, Sales by Segment, KPI strip update for selected Year | Return to active slicer-only context | NOT TESTED |
| Executive Sales by Category | Sales Trend, Profit by Region, Sales by Segment, KPI strip update for selected Category | Return to active slicer-only context | NOT TESTED |
| Executive Profit by Region | Sales Trend, Sales by Category, Sales by Segment, KPI strip update for selected Region | Return to active slicer-only context | NOT TESTED |
| Executive Sales by Segment | Sales Trend, Sales by Category, Profit by Region, KPI strip update for selected Segment | Return to active slicer-only context | NOT TESTED |
| Product Sales by Sub-Category | Product Profit chart and Product table update | Return to current slicer-only context | NOT TESTED |
| Product Profit by Sub-Category | Product Sales chart and Product table update | Return to current slicer-only context | NOT TESTED |
| Returns by Region | Ship Mode, Returns Trend, Returns by Segment, all KPI measures update | Return to current slicer-only context | NOT TESTED |
| Orders by Ship Mode | Returns by Region, Returns Trend, Returns by Segment, KPI measures update | Return to current slicer-only context | NOT TESTED |
| Returns Trend | Returns by Region, Ship Mode, Returns by Segment, KPI measures update | Return to current slicer-only context | NOT TESTED |
| Returns by Segment | Returns by Region, Ship Mode, Returns Trend, KPI measures update | Return to current slicer-only context | NOT TESTED |
| Native slicers | All connected visuals filter in combination | Removing slicer selection restores previous filter context | NOT TESTED |

Test one and multiple data marks where supported, clearing selections, slicer combinations, unrelated-visual exclusions, and measure/chart reconciliation under identical filters. Do not accept a page until every intended interaction passes.

## Desktop and mobile

- Desktop canvas and visual positions are authored in PBIR at 1280 × 720.
- A separate phone/mobile layout has **not** been authored or tested. It remains a release blocker; desktop resizing is not a substitute for mobile layout verification.
