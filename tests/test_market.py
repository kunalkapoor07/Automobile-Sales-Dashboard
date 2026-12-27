import unittest

import fetch_registrations
import market


def record(**changes):
    return {"month": "2024-01", "make": "B.M.W.", "fuel_type": "Electric",
            "vehicle_type": "Sedan", "importer_type": "AMD", "number": "3", **changes}


class Cleaning(unittest.TestCase):
    def test_importers_are_added_and_empty_rows_dropped(self):
        rows = fetch_registrations.compact([
            record(), record(importer_type="PI", number="2"), record(make="AUDI", number="0")])
        self.assertEqual([tuple(row) for row in rows], [("2024-01", "BMW", "Electric", "Sedan", 5)])

    def test_unknown_categories_stop_the_refresh(self):
        with self.assertRaises(KeyError):
            fetch_registrations.compact([record(fuel_type="Steam")])
        with self.assertRaises(ValueError):
            fetch_registrations.compact([record(number="-1")])


class SavedData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = market.load()

    def test_totals(self):
        years = market.by_year(self.rows)
        self.assertEqual(sum(years.values()), 545_462)
        self.assertEqual(years[2016], 87_504)
        self.assertEqual(years[2024], 43_022)

    def test_no_month_is_missing_or_repeated(self):
        months = {row["month"] for row in self.rows}
        self.assertEqual(len(months), 9 * 12 + 5)
        keys = [(row["month"], row["make"], row["fuel"], row["body"]) for row in self.rows]
        self.assertEqual(len(keys), len(set(keys)))

    def test_electric_share_starts_when_it_is_reported_separately(self):
        share = market.electric_share(self.rows)
        self.assertEqual(min(share), 2023)
        self.assertAlmostEqual(share[2024], 0.336, places=3)


if __name__ == "__main__":
    unittest.main()
