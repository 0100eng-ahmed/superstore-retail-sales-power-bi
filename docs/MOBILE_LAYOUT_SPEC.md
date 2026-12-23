# Mobile layout design specification

**Status: DESIGN SPECIFIED — NOT AUTHORED OR VISUALLY TESTED IN POWER BI.**

This is a separate phone-layout plan, not a substitute for the actual Power BI Mobile layout. The PBIR project currently contains desktop geometry only. Use Power BI Desktop or the Power BI Service Mobile layout view to place and validate the visuals; do not treat a resized desktop canvas as a phone layout.

## Shared mobile rules

- Use the native Power BI Mobile layout view and its narrow phone canvas.
- Keep the page title at the top and use a single vertical reading sequence.
- Place native slicers before analytical visuals; do not use decorative HTML filter controls.
- Keep cards and charts readable, preserve axis labels, and avoid horizontal clipping.
- Verify touch target size in the actual rendered phone layout.
- Preserve native chart selection, clear-selection, and slicer behavior. Do not replace these with HTML/SVG click imitations.
- Keep detailed tables below summary charts and test scrolling.

## Page 1 — Executive Overview

1. Page title and concise subtitle.
2. Order Year, Region, Segment, and Category native slicers.
3. KPI summary in two columns: Sales / Profit, Margin / Orders, Customers / Return Rate.
4. Sales Trend by Year.
5. Sales by Category.
6. Profit by Region.
7. Sales by Segment.

## Page 2 — Product Performance

1. Page title and concise subtitle.
2. Order Year, Region, Segment, and Category native slicers.
3. Sales by Sub-Category.
4. Profit by Sub-Category.
5. Product table last, with product name and product ID first, then sales, profit, and quantity. Verify that the table remains useful without forcing tiny text.

## Page 3 — Regional & Returns

1. Page title and concise subtitle.
2. Region, Order Year, and Ship Mode native slicers.
3. Return Rate and Returned Orders first, followed by Order Count, Sales, and Profit Margin.
4. Returned Orders by Region.
5. Returned Orders Trend.
6. Orders by Ship Mode.
7. Returned Orders by Segment.

## Required Desktop authoring and acceptance tests

In Power BI Desktop, open each page, switch to View → Mobile layout, place the visuals in the order above, and save the PBIP project. Verify at phone width: readable fonts, axis labels, touch targets, slicer usability, scrolling, clipping, navigation, and chart-selection / clear-selection behavior. Reconcile KPI and chart values under the same filters. Repeat in Power BI Service if Service delivery is required.

**Release status:** no mobile.json files have been authored in this handover. The actual phone layouts and their rendering remain **NOT TESTED** in the current environment.

## Microsoft references

- [Power BI Desktop project report folder and PBIR file structure](https://learn.microsoft.com/power-bi/developer/projects/projects-report)
- [Mobile layout view in Power BI](https://learn.microsoft.com/power-bi/create-reports/power-bi-create-mobile-optimized-report-mobile-layout-view)
