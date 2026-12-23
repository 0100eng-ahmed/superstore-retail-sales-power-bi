#!/usr/bin/env python3
"""Profile a Superstore workbook and emit aggregate-only results.

The script intentionally does not emit customer names, order IDs, product names,
or any other row-level values. It is safe to run against a locally-held source.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path
from typing import Any

from openpyxl import load_workbook
from openpyxl.utils.datetime import from_excel


def clean(value: Any) -> Any:
    return value.strip() if isinstance(value, str) else value


def date_value(value: Any) -> date | None:
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, (int, float)):
        try:
            converted = from_excel(value)
            return converted.date() if isinstance(converted, datetime) else converted
        except Exception:
            return None
    try:
        return date.fromisoformat(str(value).strip()[:10])
    except Exception:
        return None


def load_sheet(wb, name: str) -> tuple[list[str], list[dict[str, Any]]]:
    rows = wb[name].iter_rows(values_only=True)
    headers = [str(clean(v) or "").strip() for v in next(rows)]
    data = []
    for raw in rows:
        if all(v is None or v == "" for v in raw):
            continue
        data.append({headers[i]: clean(raw[i]) if i < len(raw) else None for i in range(len(headers))})
    return headers, data


def distinct_count(rows: list[dict[str, Any]], col: str) -> int:
    return len({r.get(col) for r in rows if r.get(col) is not None and r.get(col) != ""})


def aggregate_by(rows: list[dict[str, Any]], key: str) -> list[dict[str, Any]]:
    agg: dict[Any, dict[str, float]] = defaultdict(lambda: {"sales": 0.0, "profit": 0.0, "order_lines": 0})
    for r in rows:
        k = r.get(key)
        if k is None:
            continue
        agg[k]["sales"] += float(r.get("Sales") or 0)
        agg[k]["profit"] += float(r.get("Profit") or 0)
        agg[k]["order_lines"] += 1
    result = []
    for k in sorted(agg, key=lambda x: str(x)):
        item = {key.lower().replace(" ", "_"): k, **agg[k]}
        item["sales"] = round(item["sales"], 2)
        item["profit"] = round(item["profit"], 2)
        result.append(item)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path, help="Path to the local Excel workbook")
    parser.add_argument("--output", type=Path, help="Output JSON path (aggregate values only)")
    args = parser.parse_args()
    if not args.workbook.is_file():
        parser.error(f"Workbook not found: {args.workbook}")
    wb = load_workbook(args.workbook, read_only=True, data_only=True)
    required = {"Orders", "Return", "People"}
    if not required.issubset(set(wb.sheetnames)):
        parser.error(f"Expected sheets {sorted(required)}; found {wb.sheetnames}")

    inventory = {}
    rows_by_sheet = {}
    for name in ("Orders", "Return", "People"):
        headers, rows = load_sheet(wb, name)
        rows_by_sheet[name] = rows
        inventory[name] = {"rows": len(rows), "columns": len(headers), "headers": headers}

    orders = rows_by_sheet["Orders"]
    returns = rows_by_sheet["Return"]
    cells = sum(len(inventory[s]["headers"]) * inventory[s]["rows"] for s in inventory)
    blanks = sum(1 for sheet, rows in rows_by_sheet.items() for row in rows for col in inventory[sheet]["headers"] if row.get(col) is None or row.get(col) == "")
    order_ids = {r.get("Order ID") for r in orders if r.get("Order ID")}
    return_ids = [r.get("Order ID") for r in returns if r.get("Order ID")]
    row_ids = [r.get("Row ID") for r in orders]
    full_rows = [tuple(r.get(c) for c in inventory["Orders"]["headers"]) for r in orders]

    product_names_by_id: dict[str, set[str]] = defaultdict(set)
    ids_by_product_name: dict[str, set[str]] = defaultdict(set)
    states_by_location: dict[str, set[str]] = defaultdict(set)
    order_header_values: dict[str, dict[str, set[Any]]] = defaultdict(lambda: defaultdict(set))
    for r in orders:
        pid, pname = str(r.get("Product ID") or ""), str(r.get("Product Name") or "")
        product_names_by_id[pid].add(pname)
        ids_by_product_name[pname].add(pid)
        states_by_location[str(r.get("Location") or "")].add(str(r.get("State") or ""))
        oid = str(r.get("Order ID") or "")
        for col in ("Customer ID", "Order Date", "Ship Mode", "Segment", "Region", "State", "Postal Code"):
            order_header_values[oid][col].add(r.get(col))

    dates = [date_value(r.get("Order Date")) for r in orders]
    valid_dates = [d for d in dates if d is not None]
    by_year: dict[int, dict[str, float]] = defaultdict(lambda: {"sales": 0.0, "profit": 0.0, "order_lines": 0})
    for r in orders:
        d = date_value(r.get("Order Date"))
        if d is not None:
            a = by_year[d.year]
            a["sales"] += float(r.get("Sales") or 0)
            a["profit"] += float(r.get("Profit") or 0)
            a["order_lines"] += 1
    year_rows = [{"year": y, "sales": round(a["sales"], 2), "profit": round(a["profit"], 2), "order_lines": a["order_lines"]} for y, a in sorted(by_year.items())]

    totals = {
        "sales": round(sum(float(r.get("Sales") or 0) for r in orders), 2),
        "profit": round(sum(float(r.get("Profit") or 0) for r in orders), 2),
        "quantity": int(sum(int(r.get("Quantity") or 0) for r in orders)),
        "orders": distinct_count(orders, "Order ID"),
        "customers": distinct_count(orders, "Customer ID"),
        "product_ids": distinct_count(orders, "Product ID"),
        "product_names": distinct_count(orders, "Product Name"),
        "returned_orders": len(set(return_ids)),
    }
    totals["profit_margin"] = round(totals["profit"] / totals["sales"], 6) if totals["sales"] else None
    totals["return_order_rate"] = round(totals["returned_orders"] / totals["orders"], 6) if totals["orders"] else None
    ship_lengths = Counter(len(str(r.get("Ship Date") or "").strip()) for r in orders)
    postal_types = Counter("text" if isinstance(r.get("Postal Code"), str) else "numeric" if isinstance(r.get("Postal Code"), (int, float)) else "blank" for r in orders)

    result = {
        "source_workbook": args.workbook.name,
        "sheets": inventory,
        "profile": {
            "populated_cells": cells, "blank_cells": blanks,
            "orders_exact_duplicate_rows": len(orders) - len(set(full_rows)),
            "row_id_distinct": len(set(row_ids)), "row_id_nonblank": sum(v is not None for v in row_ids),
            "product_ids_with_multiple_names": sum(len(v) > 1 for v in product_names_by_id.values()),
            "product_names_with_multiple_ids": sum(len(v) > 1 for v in ids_by_product_name.values()),
            "location_values_with_multiple_states": sum(len(v) > 1 for v in states_by_location.values()),
            "postal_code_storage_types": dict(postal_types),
            "ship_date_text_length_counts": {str(k): v for k, v in sorted(ship_lengths.items())},
            "order_ids_with_inconsistent_header_values": sum(any(len(v) > 1 for v in fields.values()) for fields in order_header_values.values()),
            "duplicate_order_product_pairs": len(orders) - len({(r.get("Order ID"), r.get("Product ID")) for r in orders}),
            "negative_profit_order_lines": sum(float(r.get("Profit") or 0) < 0 for r in orders),
            "return_order_ids": len(set(return_ids)), "unmatched_return_order_ids": len(set(return_ids) - order_ids),
        },
        "totals": totals,
        "order_date_range": {"min": min(valid_dates).isoformat() if valid_dates else None, "max": max(valid_dates).isoformat() if valid_dates else None},
        "sales_profit_by_year": year_rows,
        "sales_profit_by_category": aggregate_by(orders, "Category"),
        "sales_profit_by_region": aggregate_by(orders, "Region"),
        "currency_code_declared": False,
        "customer_level_values_emitted": False,
    }
    output_text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output_text, encoding="utf-8")
    else:
        print(output_text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
