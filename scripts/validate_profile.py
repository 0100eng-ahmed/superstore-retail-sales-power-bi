#!/usr/bin/env python3
"""Validate the aggregate-only profile of the bundled synthetic demo workbook."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROFILE_PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "reports" / "profile_run.json"
ORDERS_HEADERS = [
    "Row ID", "Order ID", "Order Date", "Ship Date", "Ship Mode", "Customer ID",
    "Customer Name", "Segment", "Location", "State", "Postal Code", "Region",
    "Product ID", "Category", "Sub-Category", "Product Name", "Sales", "Quantity",
    "Discount", "Profit",
]


def main() -> int:
    if not PROFILE_PATH.is_file():
        print(f"FAIL: profile file not found: {PROFILE_PATH}")
        return 2
    try:
        profile = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
        sheets, quality, totals = profile["sheets"], profile["profile"], profile["totals"]
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        print(f"FAIL: profile JSON is incomplete or invalid: {exc}")
        return 2

    checks = {
        "Orders rows": sheets["Orders"]["rows"] == 9994,
        "Orders columns": sheets["Orders"]["columns"] == 20,
        "Orders exact schema": sheets["Orders"]["headers"] == ORDERS_HEADERS,
        "Return rows and schema": sheets["Return"]["rows"] == 296 and sheets["Return"]["headers"] == ["Returned", "Order ID"],
        "People rows and schema": sheets["People"]["rows"] == 4 and sheets["People"]["headers"] == ["Person", "Region"],
        "Row ID unique and complete": quality["row_id_distinct"] == 9994 and quality["row_id_nonblank"] == 9994,
        "No blank populated cells": quality["blank_cells"] == 0,
        "No exact duplicate order rows": quality["orders_exact_duplicate_rows"] == 0,
        "No inconsistent order header attributes": quality["order_ids_with_inconsistent_header_values"] == 0,
        "No duplicate order-product pairs": quality["duplicate_order_product_pairs"] == 0,
        "Product IDs have one name": quality["product_ids_with_multiple_names"] == 0,
        "Product names have one ID": quality["product_names_with_multiple_ids"] == 0,
        "Synthetic locations are unambiguous": quality["location_values_with_multiple_states"] == 0,
        "Postal codes are stored as text": quality["postal_code_storage_types"] == {"text": 9994},
        "Ship dates use ISO-length text": quality["ship_date_text_length_counts"] == {"10": 9994},
        "All returned orders are unique and matched": quality["return_order_ids"] == 296 and quality["unmatched_return_order_ids"] == 0,
        "No negative profit rows discarded": quality["negative_profit_order_lines"] > 0,
        "Distinct orders": totals["orders"] == 5009,
        "Synthetic customers": totals["customers"] == 793,
        "Synthetic products": totals["product_ids"] == 500 and totals["product_names"] == 500,
        "Returned order count": totals["returned_orders"] == 296,
        "Sales aggregate reconciliation": abs(totals["sales"] - 2130293.92) < 0.005,
        "Profit aggregate reconciliation": abs(totals["profit"] - 274162.99) < 0.005,
        "Quantity aggregate reconciliation": totals["quantity"] == 64862,
        "Profit margin reconciliation": abs(totals["profit_margin"] - 0.128697) < 0.000001,
        "Return rate reconciliation": abs(totals["return_order_rate"] - 0.059094) < 0.000001,
        "Order date range": profile["order_date_range"] == {"min": "2014-01-01", "max": "2017-12-31"},
        "Four years profiled": [row["year"] for row in profile["sales_profit_by_year"]] == [2014, 2015, 2016, 2017],
        "Three categories profiled": len(profile["sales_profit_by_category"]) == 3,
        "Four regions profiled": len(profile["sales_profit_by_region"]) == 4,
        "No currency code invented": profile["currency_code_declared"] is False,
        "No customer-level values emitted": profile["customer_level_values_emitted"] is False,
        "Source clearly identified as synthetic": profile["source_workbook"] == "SuperstoreRetail_Synthetic_Data.xlsx",
    }

    for label, passed in checks.items():
        print(("PASS" if passed else "FAIL") + ": " + label)
    failures = [label for label, passed in checks.items() if not passed]
    print(f"Synthetic profile checks: {len(checks) - len(failures)}/{len(checks)} passed")
    if failures:
        print("FAILED:", "; ".join(failures))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
