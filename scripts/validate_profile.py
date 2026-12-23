#!/usr/bin/env python3
"""Check aggregate-only workbook profile values against the supplied source baseline."""
import json
import sys
from pathlib import Path

profile_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "reports" / "profile_run.json"
profile = json.loads(profile_path.read_text(encoding="utf-8"))
checks = {
    "Orders rows": profile["sheets"]["Orders"]["rows"] == 9994,
    "Orders columns": profile["sheets"]["Orders"]["columns"] == 20,
    "Return rows": profile["sheets"]["Return"]["rows"] == 296,
    "People rows": profile["sheets"]["People"]["rows"] == 4,
    "Row ID distinct": profile["profile"]["row_id_distinct"] == 9994,
    "No exact duplicates": profile["profile"]["orders_exact_duplicate_rows"] == 0,
    "Sales reconciliation": abs(profile["totals"]["sales"] - 2297200.86) < 0.005,
    "Profit reconciliation": abs(profile["totals"]["profit"] - 286397.02) < 0.005,
    "Quantity reconciliation": profile["totals"]["quantity"] == 37873,
    "Distinct orders": profile["totals"]["orders"] == 5009,
    "Distinct customers": profile["totals"]["customers"] == 793,
    "Product ID conflicts": profile["profile"]["product_ids_with_multiple_names"] == 32,
    "Returns match": profile["profile"]["unmatched_return_order_ids"] == 0,
    "Ship Date stays inconsistent": set(profile["profile"]["ship_date_text_length_counts"]) == {"8", "9", "10"},
    "No currency inferred": profile["currency_code_declared"] is False,
    "No customer-level values emitted": profile["customer_level_values_emitted"] is False,
}
for label, ok in checks.items():
    print(("PASS" if ok else "FAIL") + ": " + label)
failed = [k for k, v in checks.items() if not v]
print(f"Profile checks: {len(checks) - len(failed)}/{len(checks)} passed")
if failed:
    print("FAILED:", ", ".join(failed))
    sys.exit(1)
