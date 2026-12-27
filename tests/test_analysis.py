import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook

from analyze import FIELDS, analyze, read_sales


def workbook(folder, *rows):
    book = Workbook()
    sheet = book.active
    sheet.title = "Automobile"
    sheet.append(FIELDS)
    for row in rows:
        sheet.append(row)
    path = Path(folder) / "sales.xlsx"
    book.save(path)
    return path


class SmallWorkbook(unittest.TestCase):
    def test_margin_uses_every_cost_and_keeps_credits(self):
        day = datetime(2024, 1, 31)
        with tempfile.TemporaryDirectory() as folder:
            path = workbook(
                folder,
                ("A", "One", "IN", day, "Coupe", 100, 60, 5, 10, 5, 5),
                ("B", "Two", "IN", day, "Coupe", 100, 95, 0, "-5", 10, 5),
                ("B", "No date", "IN", None, "Coupe", 100, 60, 0, 0, 0, 0),
                ("B", "Bad price", "IN", day, "Coupe", "unknown", 60, 0, 0, 0, 0),
            )
            result = analyze(path)
        self.assertEqual(result["skipped"], 2)
        self.assertEqual(result["summary"]["records"], 2)
        self.assertEqual(result["summary"]["extra_costs"], 30)
        self.assertEqual(result["summary"]["margin"], 15)
        self.assertEqual(result["summary"]["sold_at_loss"], 1)


class SavedWorkbook(unittest.TestCase):
    def test_known_totals(self):
        result = analyze()
        self.assertEqual(result["skipped"], 0)
        self.assertEqual(result["summary"]["records"], 457)
        self.assertEqual(result["summary"]["sales"], 31_697_940)
        self.assertEqual(result["summary"]["margin"], 10_242_517)
        self.assertEqual(result["breakdowns"]["make"][0]["make"], "Aston Martin")

    def test_client_names_are_not_read(self):
        sales, _ = read_sales()
        self.assertEqual(set(sales[0]), {"make", "model", "country", "vehicle", "month",
                                         "sale", "cost", "discount", "extras"})


if __name__ == "__main__":
    unittest.main()
