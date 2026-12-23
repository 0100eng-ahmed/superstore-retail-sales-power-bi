# Dashboard information architecture and interaction requirements

## Design system

- Primary direction: premium light executive analytics canvas with optional dark navy navigation rail.
- Surfaces: white and soft neutral grey; restrained navy/blue accent; semantic positive / warning / negative colors.
- Typography: clear hierarchy, concise chart titles, readable axis labels, consistent number formats.
- Components: aligned KPI cards, balanced chart panels, meaningful icons, subtle borders, limited shadows, and intentional whitespace.
- Do not fabricate targets, trends, benchmarks, ranks, or explanatory insights. Use neutral numeric amount formatting until currency is confirmed.

## Proposed pages

### 1. Executive Overview

**Audience / decision:** leadership review of overall retail performance.  
**KPIs:** Sales, Profit, Profit Margin, Order Count, Customer Count, Return Rate.  
**Charts:** Sales and Profit by Year; Sales and Profit by Category; Sales and Profit by Region; Sales by Segment.  
**Slicers:** Order Date, Region, Segment, Category.  
**Purpose:** show performance and where results are concentrated without claiming causal explanations.

### 2. Product & Category

**Audience / decision:** product/category portfolio review.  
**KPIs:** Sales, Profit, Profit Margin, Quantity, Distinct Product Variants.  
**Charts:** Sales/Profit by Category and Sub-Category; ranked sub-category bars; top product variants after composite key review.  
**Slicers:** Order Date, Region, Category, Sub-Category.  
**Caveat:** Product ID has 32 conflicting product-name mappings. Product-level charts must use the composite Product Variant Key and disclose that it is a provisional variant grain.

### 3. Regional Performance

**Audience / decision:** compare regional and state-level performance.  
**KPIs:** Sales, Profit, Profit Margin, Order Count.  
**Charts:** Sales and Profit by Region; ranked State bars; region-owner table.  
**Slicers:** Order Date, Region, Segment, Category.  
**Caveat:** parse Country and City from Location only after validation; use State with City for geography. A city label alone is not a unique key.

### 4. Customer Segments

**Audience / decision:** understand order and value patterns across customer segments.  
**KPIs:** Sales, Profit, Order Count, Customer Count, Average Order Value.  
**Charts:** Sales and Profit by Segment; customer count and sales by segment; top customer table only if a privacy-safe display is appropriate.  
**Slicers:** Order Date, Region, Segment, Category.  
**Privacy:** avoid exposing customer names in screenshots or public repository artifacts unless explicitly approved.

### 5. Returns & Operations

**Audience / decision:** monitor order returns and available shipping-mode mix.  
**KPIs:** Returned Orders, Return Rate, Order Count, Sales.  
**Charts:** Returned Orders by Year, Region, Segment, Ship Mode; Ship Mode mix.  
**Slicers:** Order Date, Region, Segment, Ship Mode.  
**Caveat:** Return rows are order-level and all 296 IDs match. Ship Date cannot support shipping-time KPIs until its format is resolved.

## HTML Content implementation decision

Use the HTML Content visual by Daniel Marsh-Patrick for custom KPI cards, panels, SVG charts, and other presentation elements where its verified capabilities meet the requirement. Confirm the installed edition and version before writing edition-specific markup.

HTML Content can provide genuine Power BI cross-filtering for data-bound elements, but only when its summarized dataset contains row context that Power BI can reconcile:
- Add one or more identifying columns (and optionally measures) to the visual's **Context** data role so each displayed mark has a corresponding dataset row.
- Enable the visual's cross-filter interaction property; the documented default is off.
- Render marks from those data rows (for example, via the documented templates / row rendering pattern) rather than emitting unrelated decorative SVG shapes from a single text-only measure.
- A single-measure / Values-only giant HTML string has no individual row context, so it cannot provide per-mark cross-filtering.
- Tooltips and context-menu/drillthrough behavior also depend on the visual having suitable Context fields.

The implementation must not assume that an arbitrary SVG click handler creates a Power BI selection. The HTML Content visual itself must own the interaction through its documented data-row/context mechanism. When the chart's marks cannot be mapped to the data role, use a native Power BI visual for that chart. HTML Content remains suitable for cards and panels even where no data-point interaction is needed.

Official technical references:
- [Visual Editions](https://html-content.com/docs/visual-editions)
- [Interactivity and Cross-Filtering](https://html-content.com/docs/interactivity)
- [Templates](https://html-content.com/docs/templates)
- [Diagnostics](https://html-content.com/docs/diagnostics)
- [Change Log](https://html-content.com/docs/change-log)
- [Regular AppSource listing](https://marketplace.microsoft.com/en-ae/product/WA200001930)
- [Secure AppSource listing](https://marketplace.microsoft.com/en-us/product/coacervolimited1596856650797.htmlcontent_certified)

The current documentation is for visual version 2.0. The Regular edition permits broader HTML/CSS/SVG capabilities and documented scripting patterns. HTML Content Secure is certified, sanitizes input, and supports a reduced tag/attribute subset; scripting is unavailable in Secure. Start with Secure if its supported set covers the design; use Regular only for a required capability that cannot be implemented safely in Secure. Confirm the actual installed AppSource visual, edition and version in the target Power BI Desktop before implementation. Documentation availability does not prove installation or runtime behavior in this report.

## Required interaction matrix

| Source selection | Expected targets | Clear behavior | Test status |
|---|---|---|---|
| Year/month mark in Context-enabled HTML or native chart | All time-aware KPIs and relevant charts | Clear selection restores slicer-only state | NOT TESTED |
| Category / Sub-Category mark | Sales, Profit, Margin, quantity, customer/order counts, relevant product tables | Clear selection restores slicer-only state | NOT TESTED |
| Region / State mark | Region-aware KPIs, sales/profit charts, returns | Clear selection restores slicer-only state | NOT TESTED |
| Segment mark | Segment-aware KPIs and charts | Clear selection restores slicer-only state | NOT TESTED |
| Ship Mode mark | Ship-mode breakdowns and eligible KPIs | Clear selection restores slicer-only state | NOT TESTED |
| Product Variant mark | Sales-side KPIs and charts; returned-order numerator via TREATAS | Clear selection restores slicer-only state | NOT TESTED |
| Native date / region / segment slicer | All connected visuals | Removing slicer filter restores prior state | NOT TESTED |

For every HTML chart, record its Context fields, aggregation grain, cross-filter Enable setting, selected-mark behavior, clear-selection behavior, slicer combination behavior, and targets. Test single and multiple selection where supported, no selection, and unrelated visuals. If a visual cannot pass, replace only that chart with a native visual or document the exact limitation; do not silently reduce the interaction requirement.

## Desktop and mobile

Desktop and phone layouts are separate design deliverables. The phone layout should prioritize the core KPIs, date/region filters, trend, and category/region comparisons in a readable vertical order. Validate font sizes, tap targets, clipping, scrolling, navigation, and slicer usability in the actual Power BI environment. Both layouts are NOT TESTED until a report is rendered in Power BI Desktop and the target mobile experience.
