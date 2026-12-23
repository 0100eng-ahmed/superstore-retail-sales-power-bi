#!/usr/bin/env python3
"""Generate the bundled fictional Superstore demo workbook deterministically.

All identities, orders, product labels, locations, and numeric transactions are
synthetic. This workbook is schema-compatible demo data, not source data.
"""
from __future__ import annotations

import argparse
import random
from datetime import date, datetime, timedelta
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.table import Table, TableStyleInfo

SEED = 20261223
ORDERS_HEADERS = [
    "Row ID", "Order ID", "Order Date", "Ship Date", "Ship Mode", "Customer ID",
    "Customer Name", "Segment", "Location", "State", "Postal Code", "Region",
    "Product ID", "Category", "Sub-Category", "Product Name", "Sales", "Quantity",
    "Discount", "Profit",
]
RETURN_HEADERS = ["Returned", "Order ID"]
PEOPLE_HEADERS = ["Person", "Region"]
REGIONS = ["Central", "East", "South", "West"]
SEGMENTS = ["Consumer", "Corporate", "Home Office"]
SHIP_MODES = ["Standard Class", "Second Class", "First Class", "Same Day"]
SHIP_WEIGHTS = [0.58, 0.20, 0.16, 0.06]
CAT_SUBCATS = {
    "Furniture": ["Bookcases", "Chairs", "Furnishings", "Tables"],
    "Office Supplies": ["Appliances", "Art", "Binders", "Envelopes", "Fasteners", "Labels", "Paper", "Storage", "Supplies"],
    "Technology": ["Accessories", "Copiers", "Machines", "Phones"],
}


def make_rows():
    rng = random.Random(SEED)
    customers = [
        {"id": f"SYN-C{i:04d}", "name": f"Synthetic Customer {i:04d}", "segment": rng.choice(SEGMENTS)}
        for i in range(1, 794)
    ]
    cities = [
        {"location": f"Syntheticland, City {i:03d}", "state": f"ST-{i:02d}", "postal": f"{10000+i:05d}", "region": REGIONS[(i-1) % 4]}
        for i in range(1, 81)
    ]
    products = []
    categories = list(CAT_SUBCATS)
    for i in range(1, 501):
        category = rng.choices(categories, weights=[0.24, 0.46, 0.30], k=1)[0]
        subcategory = rng.choice(CAT_SUBCATS[category])
        products.append({
            "id": f"SYN-P{i:04d}", "category": category, "subcategory": subcategory,
            "name": f"Synthetic {subcategory} Product {i:04d}",
        })

    line_counts = [2] * 3998 + [3] * 493 + [2] + [1] * 517
    rng.shuffle(line_counts)
    orders = []
    order_ids = []
    row_id = 1
    years = [2014, 2015, 2016, 2017]
    year_weights = [0.20, 0.21, 0.26, 0.33]

    def random_day(y):
        start, end = date(y, 1, 1), date(y, 12, 31)
        return start + timedelta(days=rng.randint(0, (end - start).days))

    for seq, n_lines in enumerate(line_counts, start=1):
        year = rng.choices(years, weights=year_weights, k=1)[0]
        order_date = random_day(year)
        if seq == 1:
            year, order_date = 2014, date(2014, 1, 3)
        elif seq == 2:
            year, order_date = 2017, date(2017, 12, 30)

        customer = customers[seq - 1] if seq <= len(customers) else rng.choice(customers)
        geo = rng.choice(cities)
        ship_mode = rng.choices(SHIP_MODES, weights=SHIP_WEIGHTS, k=1)[0]
        delay = 0 if ship_mode == "Same Day" else (
            rng.randint(1, 2) if ship_mode == "First Class" else
            (rng.randint(2, 3) if ship_mode == "Second Class" else rng.randint(3, 6))
        )
        ship_date = order_date + timedelta(days=delay)
        order_id = f"SYN-{year}-{seq:05d}"
        order_ids.append(order_id)

        for product in rng.sample(products, n_lines):
            quantity = rng.randint(1, 12)
            discount = rng.choices(
                [0.0, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40],
                weights=[0.23, 0.08, 0.20, 0.08, 0.24, 0.12, 0.05], k=1,
            )[0]
            sales = round(rng.lognormvariate(5.05, 0.82), 2)
            margin = rng.uniform(-0.42, -0.015) if rng.random() < 0.19 else rng.uniform(0.055, 0.36)
            profit = round(sales * margin, 2)
            orders.append([
                row_id, order_id, datetime.combine(order_date, datetime.min.time()), ship_date.isoformat(),
                ship_mode, customer["id"], customer["name"], customer["segment"], geo["location"],
                geo["state"], geo["postal"], geo["region"], product["id"], product["category"],
                product["subcategory"], product["name"], sales, quantity, discount, profit,
            ])
            row_id += 1

    returned_ids = rng.sample(order_ids, 296)
    returns = [["Yes", oid] for oid in returned_ids]
    people = [[f"Synthetic Manager - {region}", region] for region in REGIONS]
    assert len(orders) == 9994 and len(order_ids) == 5009
    return orders, returns, people


def style_sheet(ws, widths):
    ws.freeze_panes = "A2"
    ws.row_dimensions[1].height = 28
    for cell in ws[1]:
        cell.fill = PatternFill("solid", fgColor="17365D")
        cell.font = Font(bold=True, color="FFFFFF", size=10)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    for col, width in widths.items():
        ws.column_dimensions[col].width = width


def add_table(ws, name):
    table = Table(displayName=name, ref=ws.dimensions)
    table.tableStyleInfo = TableStyleInfo(
        name="TableStyleMedium2", showFirstColumn=False, showLastColumn=False,
        showRowStripes=True, showColumnStripes=False,
    )
    ws.add_table(table)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("data/synthetic/SuperstoreRetail_Synthetic_Data.xlsx"))
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    orders, returns, people = make_rows()

    wb = Workbook()
    ws_orders = wb.active
    ws_orders.title = "Orders"
    ws_returns = wb.create_sheet("Return")
    ws_people = wb.create_sheet("People")
    for ws, headers, rows in (
        (ws_orders, ORDERS_HEADERS, orders),
        (ws_returns, RETURN_HEADERS, returns),
        (ws_people, PEOPLE_HEADERS, people),
    ):
        ws.append(headers)
        for row in rows:
            ws.append(row)

    style_sheet(ws_orders, {
        "A": 10, "B": 18, "C": 13, "D": 13, "E": 18, "F": 15, "G": 26,
        "H": 16, "I": 24, "J": 12, "K": 14, "L": 12, "M": 15, "N": 20,
        "O": 18, "P": 34, "Q": 14, "R": 12, "S": 12, "T": 14,
    })
    for row in ws_orders.iter_rows(min_row=2, min_col=3, max_col=3):
        row[0].number_format = "yyyy-mm-dd"
    for row in ws_orders.iter_rows(min_row=2, min_col=17, max_col=17):
        row[0].number_format = "#,##0.00"
    for row in ws_orders.iter_rows(min_row=2, min_col=19, max_col=19):
        row[0].number_format = "0%"
    for row in ws_orders.iter_rows(min_row=2, min_col=20, max_col=20):
        row[0].number_format = "#,##0.00"
    style_sheet(ws_returns, {"A": 16, "B": 22})
    style_sheet(ws_people, {"A": 30, "B": 16})
    add_table(ws_orders, "SyntheticOrders")
    add_table(ws_returns, "SyntheticReturns")
    add_table(ws_people, "SyntheticPeople")
    wb.save(args.output)
    print(f"Generated synthetic workbook: {args.output} ({args.output.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
