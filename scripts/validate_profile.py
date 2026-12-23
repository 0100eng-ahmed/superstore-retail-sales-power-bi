#!/usr/bin/env python3
"""Validate the aggregate-only profile of the bundled synthetic demo workbook."""
import json
import sys
from pathlib import Path

profile_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "reports" / "profile_run.json"
profile = json.loads(profile_path.read_text(encoding="utf-8"))
sheets = profile["sheets"]
checks = {
    "Orders rows": sheets["Orders"]["rows"] == 9994,
    "Orders columns": sheets["Orders"]["columns"] == 20,
    "Orders schema headers": len(sheets["Orders"]["headers"]) == 20,
    "Return rows": sheets["Return"]["rows"] == 296,
    "Return columns": sheets["Return"]["columns"] == 2,
    "People rows": sheets["People"]["rows"] == 4,
    "Row ID unique": profile["profile"]["row_id_distinct"] == 9994,
    "No blank populated cells": profile["profile"]["blank_cells"] == 0,
    "No exact duplicate order rows": profile["profile"]["orders_exact_duplicate_rows"] == 0,
    "Orders count": profile["totals"]["orders"] == 5009,
    "Synthetic customers": profile["totals"]["customers"] == 793,
    "Synthetic products": profile["totals"]["product_ids"] == 500 and profile["totals"]["product_names"] == 500,
    "Positive sales aggregate": profile["totals"]["sales"] > 0,
    "All return IDs match": profile["profile"]["return_order_ids"] == 296 and profile["profile"]["unmatched_return_order_ids"] == 0,
    "Product IDs have one synthetic name": profile["profile"]["product_ids_with_multiple_names"] == 0,
    "Ship Date is ISO-length text": set(profile["profile"]["ship_date_text_length_counts"]) == {"10"},
    "No currency code invented": profile["currency_code_declared"] is False,
    "No customer-level values in profile output": profile["customer_level_values_emitted"] is False,
}
for label, ok in checks.items():
    print(("PASS" if ok else "FAIL") + ": " + label)
failed = [key for key, ok in checks.items() if not ok]
print(f"Synthetic profile checks: {len(checks) - len(failed)}/{len(checks)} passed")
if failed:
    print("FAILED:", ", ".join(failed))
    sys.exit(1)
