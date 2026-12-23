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
**Native charts:** Sales and Profit by Year; Sales and Profit by Category; Sales and Profit by Region; Sales by Segment.  
**Slicers:** Order Date, Region, Segment, Category.  
**Purpose:** show performance and where results are concentrated without claiming causal explanations.

### 2. Product & Category

**Audience / decision:** product/category portfolio review.  
**KPIs:** Sales, Profit, Profit Margin, Quantity, Distinct Product Variants.  
**Native charts:** Sales/Profit by Category and Sub-Category; ranked sub-category bars; top product variants after composite key review.  
**Slicers:** Order Date, Region, Category, Sub-Category.  
**Caveat:** Product ID has 32 conflicting product-name mappings. Product-level charts must use the composite Product Variant Key and disclose that it is a provisional variant grain.

### 3. Regional Performance

**Audience / decision:** compare regional and state-level performance.  
**KPIs:** Sales, Profit, Profit Margin, Order Count.  
**Native charts:** Sales and Profit by Region; ranked State bars; region-owner table.  
**Slicers:** Order Date, Region, Segment, Category.  
**Caveat:** parse Country and City from Location only after validation; use State with City for geography. A city label alone is not a unique key.

### 4. Customer Segments

**Audience / decision:** understand order and value patterns across customer segments.  
**KPIs:** Sales, Profit, Order Count, Customer Count, Average Order Value.  
**Native charts:** Sales and Profit by Segment; customer count and sales by segment; top customer table only if a privacy-safe display is appropriate.  
**Slicers:** Order Date, Region, Segment, Category.  
**Privacy:** avoid exposing customer names in screenshots or public repository artifacts unless explicitly approved.

### 5. Returns & Operations

**Audience / decision:** monitor order returns and available shipping-mode mix.  
**KPIs:** Returned Orders, Return Rate, Order Count, Sales.  
**Native charts:** Returned Orders by Year, Region, Segment, Ship Mode; Ship Mode mix.  
**Slicers:** Order Date, Region, Segment, Ship Mode.  
**Caveat:** Return rows are order-level and all 296 IDs match. Ship Date cannot support shipping-time KPIs until its format is resolved.

## HTML Content implementation decision

Use the HTML Content visual by Daniel Marsh-Patrick for high-quality presentation components (KPI cards, explanatory panels, labels, icons, and suitable static SVG). Prefer HTML Content Secure if its supported tag/style set meets the design because it is certified; use Regular only when a verified feature unavailable in Secure is genuinely required. Confirm the exact AppSource edition and installed version in Power BI Desktop before writing edition-specific code.

The dashboard must not rely on SVG click handlers to create Power BI selections. Native Power BI charts will be used for analytical marks that must cross-filter or highlight other visuals. HTML Content is not a substitute for native slicer controls or genuine chart data-point selection. No JavaScript-based interaction is assumed.

Official references:
- Visual editions: https://html-content.com/docs/visual-editions
- Change log: https://html-content.com/docs/change-log
- Regular AppSource listing: https://marketplace.microsoft.com/en-ae/product/WA200001930
- Secure AppSource listing: https://marketplace.microsoft.com/en-us/product/coacervolimited1596856650797.htmlcontent_certified

The official documentation lists separate Regular and Secure editions; the Regular edition has broader HTML/CSS/SVG capability, while Secure is certified and sanitizes the content. The latest documented 2.0.0 change-log entry is dated 2026-09-24. This is a planning reference, not evidence that a particular edition is installed or tested in this project.

## Required interaction matrix

| Source selection | Expected targets | Clear behavior | Test status |
|---|---|---|---|
| Year/month bar or point | All time-aware KPIs and relevant charts | Clear selection restores current slicer-only state | NOT TESTED |
| Category / Sub-Category bar | Sales, Profit, Margin, quantity, customer/order counts, relevant product tables | Clear selection restores current slicer-only state | NOT TESTED |
| Region / State bar | Region-aware KPIs, sales/profit charts, returns | Clear selection restores current slicer-only state | NOT TESTED |
| Segment bar | Segment-aware KPIs and charts | Clear selection restores current slicer-only state | NOT TESTED |
| Ship Mode bar | Ship-mode breakdowns and eligible KPIs | Clear selection restores current slicer-only state | NOT TESTED |
| Product Variant bar | Sales-side KPIs and charts; returned-order numerator via TREATAS | Clear selection restores current slicer-only state | NOT TESTED |
| Native date / region / segment slicer | All connected visuals | Removing slicer filter restores prior state | NOT TESTED |

## Desktop and mobile

Desktop and phone layouts are separate design deliverables. The phone layout should prioritize the core KPIs, date/region filters, trend, and category/region comparisons in a readable vertical order. Validate font sizes, tap targets, clipping, scrolling, navigation, and slicer usability in the actual Power BI environment. Both layouts are NOT TESTED until a report is rendered in Power BI Desktop and the target mobile experience.
