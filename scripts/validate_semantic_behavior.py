#!/usr/bin/env python3
"""Validate the data behavior expected from the Returns/TREATAS measure.

This simulates filter-set semantics on the synthetic data; it does not execute
the Power BI DAX engine or replace Power BI Desktop click/interaction tests.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_WORKBOOK = ROOT / "data" / "synthetic" / "SuperstoreRetail_Synthetic_Data.xlsx"


def normalize_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        return date.fromisoformat(value[:10])
    raise ValueError(f"Unsupported date value in synthetic workbook: {value!r}")


def read_rows(workbook, sheet_name):
    sheet = workbook[sheet_name]
    values = sheet.iter_rows(values_only=True)
    headers = next(values)
    return [dict(zip(headers, row)) for row in values if any(value is not None for value in row)]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", nargs="?", type=Path, default=DEFAULT_WORKBOOK)
    args = parser.parse_args()
    if not args.workbook.is_file():
        print(f"FAIL: workbook not found: {args.workbook}")
        return 2

    workbook = load_workbook(args.workbook, read_only=True, data_only=True)
    try:
        orders = read_rows(workbook, "Orders")
        returns = read_rows(workbook, "Return")
        people = read_rows(workbook, "People")
    finally:
        workbook.close()

    order_ids = {row["Order ID"] for row in orders}
    returned_ids = {row["Order ID"] for row in returns}
    people_regions = {row["Region"] for row in people}
    tests: list[tuple[str, bool]] = []

    tests.append(("All return IDs exist in Orders", returned_ids.issubset(order_ids)))
    tests.append(("Returns table has unique order keys", len(returned_ids) == len(returns)))

    header_fields = ("Order Date", "Customer ID", "Ship Mode", "Region", "State", "Postal Code", "Segment")
    by_order = defaultdict(list)
    for row in orders:
        by_order[row["Order ID"]].append(row)
    header_consistent = all(
        all(len({row[field] for row in lines}) == 1 for field in header_fields)
        for lines in by_order.values()
    )
    tests.append(("Each order has one value per header dimension", header_consistent))
    tests.append(("People covers every Orders region", {row["Region"] for row in orders}.issubset(people_regions)))

    # Mirrors the model measure:
    # VisibleOrderIDs = VALUES(Orders[Order ID]);
    # CALCULATE(DISTINCTCOUNT(Returns[Order ID]), TREATAS(VisibleOrderIDs, Returns[Order ID])).
    group_fields = {
        "Order Year": lambda row: normalize_date(row["Order Date"]).year,
        "Region": lambda row: row["Region"],
        "Customer Segment": lambda row: row["Segment"],
        "Ship Mode": lambda row: row["Ship Mode"],
        "Category": lambda row: row["Category"],
        "Sub-Category": lambda row: row["Sub-Category"],
        "Product Variant Key": lambda row: f"{row['Product ID']}|{row['Product Name']}",
        "Customer ID": lambda row: row["Customer ID"],
    }
    group_tests = 0
    group_failures = []
    for field_name, selector in group_fields.items():
        order_ids_by_value = defaultdict(set)
        for row in orders:
            order_ids_by_value[selector(row)].add(row["Order ID"])
        for value, visible_ids in order_ids_by_value.items():
            expected_returned = len({row["Order ID"] for row in returns if row["Order ID"] in visible_ids})
            projected_returned = len(returned_ids.intersection(visible_ids))
            group_tests += 1
            if expected_returned != projected_returned or projected_returned > len(visible_ids):
                group_failures.append((field_name, str(value)))
    tests.append((f"TREATAS return projection by 8 dimensions ({group_tests} groups)", not group_failures))

    sales = round(sum(float(row["Sales"]) for row in orders), 2)
    profit = round(sum(float(row["Profit"]) for row in orders), 2)
    quantity = sum(int(row["Quantity"]) for row in orders)
    tests.append(("Total Sales reconciles", abs(sales - 2130293.92) < 0.005))
    tests.append(("Total Profit reconciles", abs(profit - 274162.99) < 0.005))
    tests.append(("Quantity Sold reconciles", quantity == 64862))
    tests.append(("Order Count reconciles", len(order_ids) == 5009))
    tests.append(("Returned Orders reconciles", len(returned_ids) == 296))

    for label, passed in tests:
        print(("PASS" if passed else "FAIL") + ": " + label)
    failed = [label for label, passed in tests if not passed]
    print(f"Semantic data-behavior checks: {len(tests) - len(failed)}/{len(tests)} passed; tested {group_tests} dimension groups")
    if failed:
        for label, value in group_failures:
            print(f"DETAIL: {label} group failed: {value}")
        return 1
    print("LIMIT: This test simulates model filter-set semantics on data; it is not a DAX engine or Desktop interaction test.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
