# HTML Content implementation notes (Power BI)

## Current documentation snapshot

The official HTML Content documentation and release notes reviewed on 2026-12-23 describe version 2.0.0. The 2.0 release blog is dated 2026-09-29 and the change log lists 2.0.0 on 2026-09-24. AppSource rollout can take time, so the installed visual version still must be inspected in the target Power BI Desktop.

Official sources:
- https://html-content.com/docs/visual-editions
- https://html-content.com/docs/interactivity
- https://html-content.com/docs/templates
- https://html-content.com/docs/diagnostics
- https://html-content.com/docs/change-log
- https://html-content.com/blog/v2-release
- https://marketplace.microsoft.com/en-us/product/coacervolimited1596856650797.htmlcontent_certified

## Editions

Two separate AppSource visuals are available:

| Edition | Main characteristics | Appropriate use |
|---|---|---|
| HTML Content (Regular) | Broadest supported HTML/CSS/SVG within the custom visual sandbox; version 2.0 documents scripting patterns; not certified | Use only when a required capability is unavailable in Secure and the security/tenant policy permits it |
| HTML Content Secure | Certified; sanitizes HTML/CSS/SVG input; reduced tag/attribute support; no external communications; scripts unavailable | Preferred starting point when the design fits its accepted tags and sanitization behavior |

Both editions have separate visual identifiers/listings. Check the precise name, publisher, edition, and installed version before implementation. The official docs specify minimum Power BI Desktop July 2024 for both editions.

## Cross-filtering is supported under specific conditions

The visual's own documentation describes cross-filtering using the **Context** data role:

1. Add one or more columns to Context to create row context and one data point per unique combination of those fields.
2. Add any measure values needed for the mark.
3. Enable the visual's cross-filtering property (documented as off by default).
4. Render the mark(s) so they correspond to those data rows.
5. Test selection, clear-selection, interaction with native slicers, and target visuals in Power BI Desktop.

The visual cannot read arbitrary model state or write arbitrary values back. Power BI will act on a data-point selection only when it can reconcile the selected element to rows in the visual's summarized dataset.

A single-measure / Values-only HTML string has no individual data rows. Such a design can render a whole HTML composition but cannot provide per-mark cross-filtering for each chart category/point. A chart made of multiple disconnected SVG shapes is not automatically interactive just because the shapes look clickable.

Version 2.0 adds Templates (Body and Row templates), which can help render a shared HTML shell around row-level content. Use only documented template features in the verified installed edition/version. Diagnostics in 2.0 can expose processed raw HTML, sanitizer removals in Secure, captured console output, and host events while editing.

## Project decision

- Use HTML Content for KPI presentation, explanatory panels, labels, cards, and SVG visuals when appropriate.
- For an HTML-rendered analytical chart that must cross-filter, use the Context data role with real model columns at the correct aggregation grain and turn on the visual's documented cross-filtering setting.
- If the desired chart cannot be reconciled to Context rows or fails the interaction test, replace that particular chart with a native Power BI visual. Do not fake cross-filtering with decorative inline JavaScript or pretend it works.
- Native Power BI slicers remain the filter controls; decorative HTML pills are not slicers.
- For the target project's user acceptance criteria, test one and multiple selected marks where supported, clear selection, each slicer and combined slicers, unrelated-visual exclusions, and the KPI/chart totals under the same filters.

## Interaction test sheet

| Test | Required expected result | Status |
|---|---|---|
| Single data mark in HTML Context chart | Intended target visuals filter/highlight | NOT TESTED |
| Clear selected HTML mark | Prior slicer-only state returns | NOT TESTED |
| Multi-select marks | Predictable combined filter behavior where supported | NOT TESTED |
| HTML mark + native slicer | Both filters combine correctly | NOT TESTED |
| Product variant mark | Orders and the TREATAS-based returned-orders numerator use visible order IDs | NOT TESTED |
| Context-free HTML KPI card | Presentation updates from model filter context; no per-mark interaction expected | NOT TESTED |
| Secure sanitizer output | No required markup is removed | NOT TESTED |
| Desktop / Service / export consistency | Output remains readable and equivalent in target hosts | NOT TESTED |

These are documented implementation constraints, not test results. The project does not currently have Power BI Desktop available, so no visual is claimed as installed, rendered, or interaction-tested.
