import unittest

import fetch_monthly_counts
import fetch_permits
import market
import permits


def record(**changes):
    return {"month": "2024-01", "bidding_no": "1", "vehicle_class": "Category A", "quota": "1,000",
            "bids_success": "990", "bids_received": "1500", "premium": "85,000", **changes}


class Cleaning(unittest.TestCase):
    def test_keeps_car_categories_and_reads_commas(self):
        rows = fetch_permits.compact([record(), record(vehicle_class="Category D")])
        self.assertEqual(rows, [("2024-01", 1, "A", 1000, 1500, 85000)])

    def test_monthly_counts_become_rows(self):
        records = [{"DataSeries": "  Category A: Cars", "2026Jan": "2484", "2015Dec": "1", "_id": 2},
                   {"DataSeries": "  Category B: Cars", "2026Jan": "1747", "2015Dec": "1", "_id": 3}]
        self.assertEqual(fetch_monthly_counts.compact(records), [("2026-01", 2484, 1747)])

    def test_repeated_or_empty_rounds_stop_the_refresh(self):
        with self.assertRaises(ValueError):
            fetch_permits.compact([record(), record()])
        with self.assertRaises(ValueError):
            fetch_permits.compact([record(premium="0")])


class Forecast(unittest.TestCase):
    def test_quantile_interpolates(self):
        self.assertEqual(permits.quantile([3, 1, 2, 4], 0.5), 2.5)
        self.assertEqual(permits.quantile([1, 2, 3], 1), 3)

    def test_chance_counts_past_changes(self):
        prices = [100, 110, 99, 99]            # +10%, -10%, no change
        self.assertAlmostEqual(permits.chance(prices, 99), 2 / 3)
        self.assertEqual(permits.chance(prices, 200), 1)

    def test_a_forecast_cannot_see_the_round_it_predicts(self):
        rows = permits.load()
        before = permits.test_forecasts(rows, "A")
        changed = [dict(row) for row in rows]
        permits.series(changed, "A")[-1]["price"] *= 3
        after = permits.test_forecasts(changed, "A")
        # Only the last round's own miss moves, so the average rises by exactly that much.
        prices = [row["price"] for row in permits.series(rows, "A")]
        extra = (abs(prices[-1] * 3 - prices[-2]) - abs(prices[-1] - prices[-2])) / before["rounds"]
        self.assertAlmostEqual(after["average_miss"]["last"] - before["average_miss"]["last"], extra, delta=1)


class SavedData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = permits.load()

    def test_two_rounds_in_every_month_except_the_pandemic_stop(self):
        rounds = {(row["month"], row["round"]) for row in self.rows}
        months = {month for month, _ in rounds}
        missing = set(permits.months_between(min(months), max(months))) - months
        self.assertEqual(missing, {"2020-04", "2020-05", "2020-06"})
        self.assertEqual(len(rounds), 2 * len(months))

    def test_published_claims(self):
        for category in ("A", "B"):
            result = permits.test_forecasts(self.rows, category)
            self.assertEqual(min(result["average_miss"], key=result["average_miss"].get), "last")
            self.assertAlmostEqual(result["range_covered"], 0.8, delta=0.03)
            for band in result["chance_check"]:
                self.assertAlmostEqual(band["told"], band["won"], delta=0.05)

    def test_estimate_beats_last_year_and_starts_after_the_count(self):
        registrations = market.load()
        result = permits.estimate_registrations(self.rows, registrations, permits.load_counts())
        self.assertLess(result["miss"], result["miss_same_month_last_year"] * 0.6)
        self.assertGreater(min(result["estimates"]), max(row["month"] for row in registrations))
        self.assertLess(result["later"]["miss"], result["later"]["miss_same_month_last_year"] * 0.6)

    def test_the_two_official_counts_agree(self):
        by_make = {}
        for row in market.load():
            by_make[row["month"]] = by_make.get(row["month"], 0) + row["registrations"]
        counts = permits.load_counts()
        for month, number in by_make.items():
            self.assertAlmostEqual(counts[month] / number, 1, delta=0.04, msg=month)


if __name__ == "__main__":
    unittest.main()
