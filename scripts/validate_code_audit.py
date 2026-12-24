#!/usr/bin/env python3
"""Cross-file regression audit for PBIP, TMDL, DAX, and Power Query sources.

This is a static consistency test; it does not execute Power BI's Tabular,
DAX, or Power Query engines.
"""
from __future__ import annotations

import json
import re
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ERRORS: list[str] = []


def fail(message: str) -> None:
    ERRORS.append(message)


def compact_expression(text: str) -> str:
    """Remove comments and insignificant whitespace, preserving string literals."""
    text = re.sub(r"(?m)^\s*//[^\n]*", "", text)
    out: list[str] = []
    inside = False
    index = 0
    while index < len(text):
        char = text[index]
        if char == '"':
            out.append(char)
            if inside and index + 1 < len(text) and text[index + 1] == '"':
                out.append('"')
                index += 2
                continue
            inside = not inside
            index += 1
            continue
        if inside or not char.isspace():
            out.append(char)
        index += 1
    return "".join(out)


def extract_m_expression(text: str) -> str:
    lines = text.splitlines()
    start = next((i for i, line in enumerate(lines) if line.strip() == "let"), None)
    if start is None:
        raise ValueError("No top-level let expression")
    indent = len(lines[start]) - len(lines[start].lstrip())
    for end in range(start + 1, len(lines)):
        line = lines[end]
        if line.strip() == "in" and len(line) - len(line.lstrip()) == indent:
            return "\n".join(lines[start:end + 2])
    raise ValueError("No top-level in expression")


def extract_embedded_partition(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    partition = re.search(r"(?m)^\s*partition\s+'[^']+'\s*=\s*m\s*$", text)
    if not partition:
        raise ValueError(f"No M partition in {path.name}")
    source = re.search(r"(?m)^\s*source\s*=\s*$", text[partition.end():])
    if not source:
        raise ValueError(f"No source block in {path.name}")
    block = text[partition.end() + source.end():]
    return textwrap.dedent(block).strip()


def normalize_m_pair(external_path: Path, embedded_path: Path) -> tuple[str, str]:
    external = extract_m_expression(external_path.read_text(encoding="utf-8"))
    embedded = extract_embedded_partition(embedded_path)
    external = external.replace(
        "Source = Excel.Workbook(File.Contents(SourceFilePath), null, true),",
        "Source = SourceWorkbook,",
    )
    return compact_expression(external), compact_expression(embedded)


def find_unquoted_punctuated_field_access(text: str) -> list[str]:
    """Find M field selectors that use punctuation without a quoted identifier.

    M generalized identifiers allow blanks, but punctuation such as '-' must
    be quoted in a field selector, for example [#"Sub-Category"].
    """
    text = re.sub(r"(?m)^\s*//[^\n]*", "", text)
    # Mask normal text literals. A quoted identifier remains recognizable by '#'.
    text = re.sub(r'"(?:[^"]|"")*"', '""', text)
    problems: list[str] = []
    for match in re.finditer(r"\[([^\[\]]*)\]", text):
        field = match.group(1).strip()
        if not field or field.startswith("#") or "=" in field:
            continue
        if any(char in field for char in "-+*/\\\\"):
            problems.append(field)
    return problems


def extract_tmdl_measures(table_text: str) -> dict[str, str]:
    matches = list(re.finditer(r"(?m)^\s*measure\s+'([^']+)'\s*=\s*\n", table_text))
    result: dict[str, str] = {}
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(table_text)
        block = table_text[match.end():end]
        block = re.split(r"(?m)^\s*(?:formatString|displayFolder|lineageTag):", block)[0]
        block = "\n".join(line for line in block.splitlines() if not line.lstrip().startswith("///"))
        result[match.group(1)] = compact_expression(block)
    return result


def extract_reference_measures(text: str) -> dict[str, str]:
    matches = [
        match for match in re.finditer(r"(?m)^([A-Za-z][A-Za-z0-9 _-]*?)\s*=\s*\n", text)
        if not match.group(1).strip().startswith("VAR ")
    ]
    result: dict[str, str] = {}
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        result[match.group(1).strip()] = compact_expression(text[match.end():end])
    return result


def main() -> int:
    model_dir = ROOT / "SuperstoreRetail.SemanticModel" / "definition"
    tables_dir = model_dir / "tables"
    table_texts = {path.stem: path.read_text(encoding="utf-8") for path in tables_dir.glob("*.tmdl")}

    # 1) Relationship declarations must not carry unsupported Description metadata.
    rel_text = (model_dir / "relationships.tmdl").read_text(encoding="utf-8")
    if re.search(r"(?m)^\s*///", rel_text):
        fail("relationships.tmdl contains TMDL triple-slash description annotations")
    blocks = [block for block in re.split(r"(?m)(?=^relationship\s+)", rel_text) if block.lstrip().startswith("relationship ")]
    if len(blocks) != 6:
        fail(f"Expected six relationships; found {len(blocks)}")
    for index, block in enumerate(blocks, start=1):
        if re.search(r"(?im)^\s*description\s*:", block):
            fail(f"Relationship {index} contains unsupported explicit description metadata")
        if "crossFilteringBehavior: oneDirection" not in block or not re.search(r"(?m)^\s*isActive\s*$", block):
            fail(f"Relationship {index} is not active and single-direction")

    # 1b) TMDL multiline DAX expressions must be indented deeper than measure properties.
    measure_count = 0
    for table_path in sorted(tables_dir.glob("*.tmdl")):
        lines = table_path.read_text(encoding="utf-8").splitlines()
        for index, line in enumerate(lines):
            stripped = line.lstrip("\t ")
            prefix = line[:len(line) - len(stripped)]
            if not (stripped.startswith("measure ") and stripped.rstrip().endswith("=")):
                continue
            measure_count += 1
            if " " in prefix:
                fail(f"TMDL measure uses spaces in indentation: {table_path.name}:{index + 1}")
            measure_indent = len(prefix)
            property_indent = measure_indent + 1
            property_index = None
            for candidate in range(index + 1, len(lines)):
                current = lines[candidate]
                current_stripped = current.lstrip("\t ")
                current_prefix = current[:len(current) - len(current_stripped)]
                if not current_stripped:
                    continue
                if len(current_prefix) == property_indent and any(
                    current_stripped.startswith(key + ":")
                    for key in ("formatString", "formatStringDefinition", "displayFolder", "lineageTag")
                ):
                    property_index = candidate
                    break
                if len(current_prefix) <= measure_indent and current_stripped.startswith(
                    ("measure ", "column ", "partition ", "hierarchy ", "table ")
                ):
                    break
            if property_index is None:
                fail(f"No direct measure property boundary found: {table_path.name}:{index + 1}")
                continue
            expression_lines = [
                current for current in lines[index + 1:property_index]
                if current.strip()
            ]
            if not expression_lines:
                fail(f"Empty multiline DAX expression: {table_path.name}:{index + 1}")
                continue
            expression_indents = [
                len(current) - len(current.lstrip("\t "))
                for current in expression_lines
            ]
            if min(expression_indents) <= property_indent:
                fail(
                    f"Multiline DAX expression is not indented deeper than its properties: "
                    f"{table_path.name}:{index + 1}"
                )
    if measure_count != 19:
        fail(f"Expected 19 measures across TMDL tables; found {measure_count}")

    # 2) Match standalone DAX measure names and formulas to embedded TMDL measures.
    embedded_measures: dict[str, str] = {}
    for table_text in table_texts.values():
        embedded_measures.update(extract_tmdl_measures(table_text))
    reference_measures = extract_reference_measures((ROOT / "dax" / "Measures.dax").read_text(encoding="utf-8"))
    if set(embedded_measures) != set(reference_measures):
        fail(
            "DAX measure name mismatch: "
            f"missing={sorted(set(embedded_measures) - set(reference_measures))}; "
            f"extra={sorted(set(reference_measures) - set(embedded_measures))}"
        )
    for name in set(embedded_measures) & set(reference_measures):
        if embedded_measures[name] != reference_measures[name]:
            fail(f"DAX formula drift for measure: {name}")

    # 3) Match reusable M scripts to embedded TMDL partitions.
    for external_name, table_name in (
        ("Orders.m", "Orders"),
        ("People.m", "People"),
        ("Returns.m", "Returns"),
        ("DimProductVariant.m", "DimProductVariant"),
    ):
        try:
            external, embedded = normalize_m_pair(
                ROOT / "power-query" / external_name,
                tables_dir / f"{table_name}.tmdl",
            )
            if external != embedded:
                fail(f"Power Query step/formula drift: power-query/{external_name} vs {table_name}.tmdl")
        except (OSError, ValueError) as exc:
            fail(f"Power Query parity check failed for {external_name}: {exc}")

    # 4) Inspect every standalone M file and every M partition in the TMDL model
    # for field selectors that use punctuation without a quoted identifier.
    m_sources: list[tuple[str, str]] = []
    for m_path in sorted((ROOT / "power-query").glob("*.m")):
        m_sources.append((m_path.relative_to(ROOT).as_posix(), m_path.read_text(encoding="utf-8")))
    for table_path in sorted(tables_dir.glob("*.tmdl")):
        try:
            m_sources.append((
                table_path.relative_to(ROOT).as_posix(),
                extract_embedded_partition(table_path),
            ))
        except ValueError:
            continue
    for source_name, m_text in m_sources:
        for field in find_unquoted_punctuated_field_access(m_text):
            fail(f'Invalid unquoted punctuation in M field selector {source_name}: [{field}]; use [#"{field}"]')

    # 4) Build a field inventory from TMDL to validate the PBIR query bindings.
    model_inventory: dict[str, dict[str, set[str]]] = {}
    for file_path, table_text in table_texts.items():
        table_match = re.search(r"(?m)^table\s+'([^']+)'\s*$", table_text)
        if not table_match:
            fail(f"Missing TMDL table declaration in {file_path}.tmdl")
            continue
        table_name = table_match.group(1)
        columns, measures = set(), set()
        for match in re.finditer(r"(?m)^\s*column\s+(?:'([^']+)'|([^\s=]+))\s*$", table_text):
            columns.add(match.group(1) or match.group(2))
        for match in re.finditer(r"(?m)^\s*measure\s+'([^']+)'\s*=\s*$", table_text):
            measures.add(match.group(1))
        model_inventory[table_name] = {"columns": columns, "measures": measures}

    definition = ROOT / "SuperstoreRetail.Report" / "definition"
    page_manifest = json.loads((definition / "pages" / "pages.json").read_text(encoding="utf-8"))
    page_ids = page_manifest.get("pageOrder", [])
    if len(page_ids) != 3 or len(page_ids) != len(set(page_ids)):
        fail(f"Expected three unique report pages; found {len(page_ids)}")
    if page_manifest.get("activePageName") not in page_ids:
        fail("PBIR active page is not present in pageOrder")

    visual_count = interaction_count = html_count = slicer_count = 0
    chart_counts: dict[str, int] = {}
    for page_id in page_ids:
        page_dir = definition / "pages" / page_id
        page_path = page_dir / "page.json"
        if not page_path.is_file():
            fail(f"Missing PBIR page file: {page_id}")
            continue
        page = json.loads(page_path.read_text(encoding="utf-8"))
        if page.get("name") != page_id:
            fail(f"Page ID/folder mismatch: {page_id}")
        width, height = page.get("width", 1280), page.get("height", 720)
        visual_map: dict[str, str] = {}
        for visual_path in sorted((page_dir / "visuals").glob("*/visual.json")):
            visual = json.loads(visual_path.read_text(encoding="utf-8"))
            visual_id = visual.get("name")
            visual_type = visual.get("visual", {}).get("visualType")
            if not visual_id or visual_id != visual_path.parent.name or visual_id in visual_map:
                fail(f"Invalid or duplicate visual ID: {visual_path.relative_to(ROOT)}")
                continue
            visual_map[visual_id] = visual_type
            visual_count += 1
            chart_counts[visual_type] = chart_counts.get(visual_type, 0) + 1
            if visual_type == "slicer":
                slicer_count += 1
            if visual_type == "htmlContent443BE3AD55E043BF878BED274D3A6865":
                html_count += 1

            pos = visual.get("position", {})
            try:
                x, y = float(pos["x"]), float(pos["y"])
                w, h = float(pos["width"]), float(pos["height"])
                if min(x, y, w, h) < 0 or x + w > width + 0.01 or y + h > height + 0.01:
                    fail(f"Visual outside canvas {page_id}/{visual_id}: {pos}")
            except (KeyError, TypeError, ValueError):
                fail(f"Malformed visual position {page_id}/{visual_id}")

            query_state = visual.get("visual", {}).get("query", {}).get("queryState", {})
            if not query_state:
                fail(f"Visual queryState is empty: {page_id}/{visual_id}")
            field_refs = 0

            def walk_fields(node) -> None:
                nonlocal field_refs
                if isinstance(node, dict):
                    for field_kind in ("Column", "Measure"):
                        field = node.get(field_kind)
                        if isinstance(field, dict):
                            entity = field.get("Expression", {}).get("SourceRef", {}).get("Entity")
                            prop = field.get("Property")
                            field_refs += 1
                            if entity not in model_inventory:
                                fail(f"Unknown model table in visual {page_id}/{visual_id}: {entity}")
                            else:
                                available = model_inventory[entity]["columns"] if field_kind == "Column" else model_inventory[entity]["measures"]
                                if prop not in available:
                                    fail(f"Unknown {field_kind.lower()} in visual {page_id}/{visual_id}: {entity}[{prop}]")
                    for child in node.values():
                        walk_fields(child)
                elif isinstance(node, list):
                    for child in node:
                        walk_fields(child)

            walk_fields(query_state)
            if field_refs == 0:
                fail(f"Visual has no recognized model field binding: {page_id}/{visual_id}")
            if visual_type == "htmlContent443BE3AD55E043BF878BED274D3A6865":
                query_text = json.dumps(query_state)
                if not any(name in query_text for name in ("HTML Executive KPI Strip", "HTML Executive Context Panel")):
                    fail("HTML Content Secure visual is not bound to a recognized dashboard presentation measure")

        interactions = page.get("visualInteractions", [])
        interaction_count += len(interactions)
        actual_pairs: set[tuple[str, str]] = set()
        for item in interactions:
            source, target = item.get("source"), item.get("target")
            if source not in visual_map or target not in visual_map:
                fail(f"Interaction references missing visual on {page_id}: {source} -> {target}")
                continue
            if visual_map[source] not in {"barChart", "columnChart", "lineChart", "donutChart"} or source == target or item.get("type") != "DataFilter":
                fail(f"Invalid chart interaction on {page_id}: {source} -> {target}")
            actual_pairs.add((source, target))
        charts = {name for name, kind in visual_map.items() if kind in {"barChart", "columnChart", "lineChart", "donutChart"}}
        targets = {name for name, kind in visual_map.items() if kind in {"barChart", "columnChart", "lineChart", "donutChart", "cardVisual", "tableEx", "htmlContent443BE3AD55E043BF878BED274D3A6865"}}
        expected_pairs = {(source, target) for source in charts for target in targets if source != target}
        if actual_pairs != expected_pairs:
            fail(f"Interaction matrix mismatch on {page_id}: expected {len(expected_pairs)}, found {len(actual_pairs)}")

    if visual_count != 33 or interaction_count != 70 or html_count != 4 or slicer_count != 11:
        fail(f"Unexpected report inventory: visuals={visual_count}, interactions={interaction_count}, HTML={html_count}, slicers={slicer_count}")
    if chart_counts.get("barChart") != 5 or chart_counts.get("columnChart") != 2 or chart_counts.get("lineChart") != 2 or chart_counts.get("donutChart") != 1:
        fail(f"Unexpected native chart type inventory: {chart_counts}")

    # 5) Executive UI acceptance: full-page shell plus native KPI and chart layout.
    overview_page = next((definition / "pages" / pid for pid in page_ids
                          if json.loads((definition / "pages" / pid / "page.json").read_text(encoding="utf-8")).get("displayName") == "Executive Overview"), None)
    if overview_page is None:
        fail("Executive Overview page is missing")
    else:
        overview_visuals = [
            json.loads(path.read_text(encoding="utf-8"))
            for path in (overview_page / "visuals").glob("*/visual.json")
        ]
        shell_visuals = [
            visual for visual in overview_visuals
            if visual.get("visual", {}).get("visualType") == "htmlContent443BE3AD55E043BF878BED274D3A6865"
            and any(
                projection.get("field", {}).get("Measure", {}).get("Property") == "HTML Executive KPI Strip"
                for projection in visual.get("visual", {}).get("query", {}).get("queryState", {}).get("content", {}).get("projections", [])
            )
        ]
        if len(shell_visuals) != 1 or shell_visuals[0].get("position", {}).get("width") != 1280 or shell_visuals[0].get("position", {}).get("height") != 720:
            fail("Executive Overview must have one full-canvas HTML dashboard shell")
        overview_types = [visual.get("visual", {}).get("visualType") for visual in overview_visuals]
        if overview_types.count("cardVisual") != 6 or overview_types.count("donutChart") != 1:
            fail("Executive Overview must contain six native KPI cards and one native product-mix donut")
        if not any(
            visual.get("visual", {}).get("query", {}).get("queryState", {}).get("content", {}).get("projections", [{}])[0]
                .get("field", {}).get("Measure", {}).get("Property") == "HTML Executive Context Panel"
            for visual in overview_visuals
            if visual.get("visual", {}).get("visualType") == "htmlContent443BE3AD55E043BF878BED274D3A6865"
        ):
            fail("Executive Overview is missing its returns/data-source context panel")

    # 6) Release hygiene; keep only the synthetic workbook in the public package.
    for path in ROOT.rglob("*"):
        if path.is_dir() and path.name in {"__pycache__", ".pytest_cache", ".mypy_cache"}:
            fail(f"Build cache found in package: {path.relative_to(ROOT)}")
        if path.is_file() and path.suffix.lower() in {".pyc", ".pyo", ".tmp", ".bak", ".xls", ".xlsm", ".pbix"}:
            fail(f"Unexpected generated/raw file found in package: {path.relative_to(ROOT)}")
    xlsx_files = sorted(path.relative_to(ROOT).as_posix() for path in ROOT.rglob("*.xlsx"))
    if xlsx_files != ["data/synthetic/SuperstoreRetail_Synthetic_Data.xlsx"]:
        fail(f"Unexpected workbook inventory in package: {xlsx_files}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8").lower()
    for phrase in ("fully synthetic", "not a compiled `.pbix`", "sourcefilepath", "data\\synthetic\\superstoreretail_synthetic_data.xlsx"):
        if phrase not in readme:
            fail(f"README is missing required data/format/setup disclosure: {phrase}")

    if ERRORS:
        print(f"CODE AUDIT: FAIL ({len(ERRORS)} issue(s))")
        for error in ERRORS:
            print("FAIL:", error)
        return 1

    print("CODE AUDIT: PASS")
    print(f"DAX measures parity: {len(embedded_measures)} measures; names and normalized formulas match")
    print("Power Query parity: Orders / People / Returns / DimProductVariant standalone scripts match embedded TMDL partitions")
    print("M lexical audit: no unquoted punctuation in field selectors across all standalone scripts and embedded partitions")
    print("PBIR field and interaction audit: all 33 visuals bind to existing model fields within canvas bounds")
    print("TMDL relationship compatibility: six active single-direction relationships; no description metadata")
    print("Package hygiene: synthetic workbook only; no PBIX, raw XLS/XLSM, or Python cache artifacts")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
