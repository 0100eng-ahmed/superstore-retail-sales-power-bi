#!/usr/bin/env python3
"""Static PBIP/PBIR/TMDL integrity check; not a Power BI runtime test."""
from __future__ import annotations
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "SuperstoreRetail.Report" / "definition"
MODEL = ROOT / "SuperstoreRetail.SemanticModel" / "definition"
errors: list[str] = []

required = [
    ROOT / "SuperstoreRetail.pbip",
    ROOT / "SuperstoreRetail.Report" / "definition.pbir",
    ROOT / "SuperstoreRetail.SemanticModel" / "definition.pbism",
    REPORT / "report.json",
    REPORT / "pages" / "pages.json",
    MODEL / "model.tmdl",
    MODEL / "relationships.tmdl",
    MODEL / "expressions.tmdl",
]
for path in required:
    if not path.is_file():
        errors.append(f"Missing required file: {path.relative_to(ROOT)}")
if errors:
    print("FAIL: missing project entry points")
    print("\n".join(errors))
    raise SystemExit(1)

json_files = [p for p in ROOT.rglob("*") if p.is_file() and p.suffix.lower() in {".json", ".pbip", ".pbir", ".pbism"}]
for path in json_files:
    try:
        json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"Invalid JSON: {path.relative_to(ROOT)}: {exc}")

# TMDL table names and lineage tags.
table_files = list((MODEL / "tables").glob("*.tmdl"))
table_names = []
lineage_tags = []
for path in table_files:
    body = path.read_text(encoding="utf-8")
    match = re.search(r"^table\s+'?([^'\n]+)'?\s*$", body, re.M)
    if not match:
        errors.append(f"Missing table declaration: {path.name}")
    else:
        table_names.append(match.group(1))
    lineage_tags.extend(re.findall(r"lineageTag:\s*([0-9a-fA-F-]{36})", body))
expected_tables = {"Orders", "Returns", "People", "DimOrder", "DimCustomer", "DimProductVariant", "DimDate"}
if set(table_names) != expected_tables:
    errors.append(f"TMDL table mismatch: {sorted(table_names)}")
if len(lineage_tags) != len(set(lineage_tags)):
    errors.append("Duplicate TMDL lineage tags")

rels = (MODEL / "relationships.tmdl").read_text(encoding="utf-8")
rel_blocks = [b for b in re.split(r"(?=^relationship\s+)", rels, flags=re.M) if b.startswith("relationship ")]
if len(rel_blocks) != 6:
    errors.append(f"Expected 6 relationships, found {len(rel_blocks)}")
for block in rel_blocks:
    if "crossFilteringBehavior: oneDirection" not in block or not re.search(r"^\s*isActive\s*$", block, re.M):
        errors.append("Relationship must be active and single-direction")
expr = (MODEL / "expressions.tmdl").read_text(encoding="utf-8")
if 'expression SourceFilePath = ""' not in expr or "expression SourceWorkbook = Excel.Workbook(File.Contents(SourceFilePath), null, true)" not in expr:
    errors.append("Shared workbook connection / blank SourceFilePath parameter missing")

pages_meta = json.loads((REPORT / "pages" / "pages.json").read_text(encoding="utf-8"))
page_ids = pages_meta.get("pageOrder", [])
visual_total = interaction_total = html_total = 0
for page_id in page_ids:
    page_dir = REPORT / "pages" / page_id
    page_file = page_dir / "page.json"
    if not page_file.exists():
        errors.append(f"Missing page.json: {page_id}")
        continue
    page = json.loads(page_file.read_text(encoding="utf-8"))
    visual_map = {}
    for visual_file in (page_dir / "visuals").glob("*/visual.json"):
        visual = json.loads(visual_file.read_text(encoding="utf-8"))
        name = visual.get("name")
        vtype = visual.get("visual", {}).get("visualType")
        if not name or name != visual_file.parent.name:
            errors.append(f"Visual id/folder mismatch: {visual_file.relative_to(ROOT)}")
        visual_map[name] = vtype
        visual_total += 1
        if vtype == "htmlContent443BE3AD55E043BF878BED274D3A6865":
            html_total += 1
    interactions = page.get("visualInteractions", [])
    interaction_total += len(interactions)
    actual = set()
    for item in interactions:
        src, tgt = item.get("source"), item.get("target")
        if src not in visual_map or tgt not in visual_map:
            errors.append(f"Interaction points to missing visual on {page_id}")
            continue
        if visual_map[src] not in {"barChart", "columnChart", "lineChart"} or src == tgt or item.get("type") != "DataFilter":
            errors.append(f"Unexpected interaction definition on {page_id}")
        actual.add((src, tgt))
    charts = {n for n, t in visual_map.items() if t in {"barChart", "columnChart", "lineChart"}}
    targets = {n for n, t in visual_map.items() if t in {"cardVisual", "tableEx", "htmlContent443BE3AD55E043BF878BED274D3A6865"}}
    expected = {(s, t) for s in charts for t in charts | targets if s != t}
    if actual != expected:
        errors.append(f"Interaction matrix incomplete on {page_id}: expected {len(expected)}, found {len(actual)}")

if len(page_ids) != 3:
    errors.append(f"Expected 3 pages, found {len(page_ids)}")
if visual_total != 24:
    errors.append(f"Expected 24 visuals, found {visual_total}")
if interaction_total != 36:
    errors.append(f"Expected 36 DataFilter interactions, found {interaction_total}")
if html_total != 1:
    errors.append(f"Expected one HTML Content Secure presentation visual, found {html_total}")
if list(ROOT.rglob("*.xlsx")) or list(ROOT.rglob("*.xls")):
    errors.append("Raw Excel workbook must not be included in the project directory")

print("STATIC PBIP VALIDATION")
print(f"JSON files: {len(json_files)} | TMDL tables: {len(table_files)} | Relationships: {len(rel_blocks)}")
print(f"Pages: {len(page_ids)} | Visuals: {visual_total} | DataFilter interactions: {interaction_total} | HTML Content Secure: {html_total}")
if errors:
    print(f"Errors: {len(errors)}")
    for error in errors:
        print("FAIL:", error)
    raise SystemExit(1)
print("PASS: JSON structure, TMDL inventory, relationship metadata, source parameter, visual inventory, and interaction matrix")
print("NOTE: Static checks do not replace Power BI Desktop refresh, rendering, interaction, or PBIX tests.")
