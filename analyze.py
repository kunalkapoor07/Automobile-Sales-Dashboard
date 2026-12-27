"""Read the classic car sales workbook and total it with SQL."""
import argparse
import json
import math
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

from openpyxl import load_workbook

DEFAULT = Path(__file__).resolve().parent / "data" / "classic_car_sales.xlsx"
MONEY = ("SalePrice", "CostPrice", "TotalDiscount")
EXTRAS = ("DeliveryCharge", "SpareParts", "LaborCost")
FIELDS = ("Make", "Model", "CountryName", "InvoiceDate", "VehicleType", *MONEY, *EXTRAS)
GROUPS = ("make", "country", "month", "vehicle")
MEASURES = """COUNT(*) AS records, SUM(sale) AS sales, SUM(cost) AS car_cost,
    SUM(extras) AS extra_costs, SUM(discount) AS discounts,
    SUM(sale - cost - extras) AS margin,
    SUM(sale - cost - extras < 0) AS sold_at_loss"""


def money(value, allow_credit=False):
    try:
        amount = float(value)
    except (TypeError, ValueError):
        return None
    return amount if math.isfinite(amount) and (amount >= 0 or allow_credit) else None


def read_sales(path=DEFAULT):
    """Return (sales, skipped). Client names are never read out of the workbook."""
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = workbook["Automobile"].iter_rows(values_only=True)
        header = next(rows)
        columns = {field: header.index(field) for field in FIELDS}
        sales, skipped = [], 0
        for row in rows:
            record = {field: row[column] for field, column in columns.items()}
            amounts = {field: money(record[field]) for field in MONEY}
            # 44 sales have a negative delivery charge. It is kept as a credit.
            extras = [money(record[field], allow_credit=True) for field in EXTRAS]
            if (not isinstance(record["InvoiceDate"], datetime) or None in amounts.values() or None in extras
                    or not record["Make"] or not record["CountryName"]):
                skipped += 1
                continue
            sales.append({
                "make": str(record["Make"]).strip(),
                "model": str(record["Model"] or "Unknown").strip(),
                "country": str(record["CountryName"]).strip(),
                "vehicle": str(record["VehicleType"] or "Unknown").strip(),
                "month": record["InvoiceDate"].strftime("%Y-%m"),
                "sale": amounts["SalePrice"],
                "cost": amounts["CostPrice"],
                "discount": amounts["TotalDiscount"],
                "extras": sum(extras),
            })
        return sales, skipped
    finally:
        workbook.close()


def analyze(path=DEFAULT):
    sales, skipped = read_sales(path)
    with closing(sqlite3.connect(":memory:")) as db:
        db.row_factory = sqlite3.Row
        db.execute("""CREATE TABLE sales (make TEXT, model TEXT, country TEXT, vehicle TEXT, month TEXT,
                      sale REAL, cost REAL, discount REAL, extras REAL)""")
        db.executemany("""INSERT INTO sales VALUES
                          (:make, :model, :country, :vehicle, :month, :sale, :cost, :discount, :extras)""", sales)
        summary = dict(db.execute(f"SELECT {MEASURES} FROM sales").fetchone())
        # Column names come from the fixed GROUPS tuple, never from input.
        breakdowns = {
            group: [dict(row) for row in db.execute(
                f"SELECT {group}, {MEASURES} FROM sales GROUP BY {group} "
                f"ORDER BY {'month' if group == 'month' else 'sales DESC'}")]
            for group in GROUPS
        }
    return {"summary": summary, "skipped": skipped, "breakdowns": breakdowns}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = json.dumps(analyze(args.input), indent=2, allow_nan=False)
    if args.output:
        args.output.write_text(result + "\n", encoding="utf-8")
    else:
        print(result)
