"""Open the page in Chrome and compare it with the Python totals."""
import unittest
from pathlib import Path

from playwright.sync_api import sync_playwright

import analyze
import market
import permits

PAGE = (Path(__file__).resolve().parents[1] / "docs" / "index.html").as_uri()


class Page(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch(channel="chrome")

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()

    area = "#market"

    def setUp(self):
        self.errors = []
        self.page = self.browser.new_page(viewport={"width": 390, "height": 800})
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.page.goto(PAGE + self.area)

    def tearDown(self):
        overflow = self.page.evaluate("document.documentElement.scrollWidth - innerWidth")
        self.page.close()
        self.assertEqual(self.errors, [])
        self.assertLessEqual(overflow, 0, "the page scrolls sideways on a phone")

    def figure(self, area, number=0):
        return self.page.locator(f"#{area}-figures dd").nth(number).inner_text()


class MarketAndDealer(Page):
    def test_market_filters_match_python(self):
        rows = market.load()
        self.assertIn(f"{sum(row['registrations'] for row in rows):,}", self.figure("market"))
        self.page.select_option("#from", "2024")
        self.page.select_option("#to", "2024")
        self.page.select_option("#fuel", "Electric")
        expected = sum(row["registrations"] for row in rows
                       if row["month"].startswith("2024") and row["fuel"] == "Electric")
        self.assertIn(f"{expected:,}", self.figure("market"))

    def test_makes_can_be_compared(self):
        for make in ("Toyota", "Honda"):
            self.page.locator("#makes button", has_text=make).click()
        title = self.page.locator("#trend-title").inner_text()
        self.assertIn("Toyota", title)
        self.assertIn("Honda", title)

    def test_classic_tab_by_keyboard_matches_python(self):
        self.page.locator("#tab-market").press("ArrowRight")
        self.assertTrue(self.page.locator("#classic").is_visible())
        losses = analyze.analyze()["summary"]["sold_at_loss"]
        self.assertIn(str(losses), self.page.locator("#classic-headline").inner_text())

        self.page.select_option("#c-country", "France")
        french = [row for row in analyze.read_sales()[0] if row["country"] == "France"]
        self.assertIn(f"{len(french)} cars", self.page.locator("#classic-figures").inner_text())

    def test_csv_download(self):
        self.page.locator("#market details summary").first.click()
        with self.page.expect_download() as download:
            self.page.locator("#market-csv").click()
        text = Path(download.value.path()).read_text(encoding="utf-8-sig")
        self.assertIn("Toyota", text)

    def test_unknown_address_opens_the_first_tab(self):
        self.page.goto("about:blank")
        self.page.goto(PAGE + "#nothing")
        self.assertTrue(self.page.locator("#permits").is_visible())


class PermitPrices(Page):
    area = "#permits"

    def test_chance_and_range_match_python(self):
        for category in ("A", "B"):
            prices = [row["price"] for row in permits.series(permits.load(), category)]
            self.page.check(f"input[name=category][value={category}]")
            low, high = permits.next_range(prices)
            shown = self.page.evaluate("c => nextRange(DATA.permits[c].price)", category)
            self.assertAlmostEqual(shown[0], low, places=4)
            self.assertAlmostEqual(shown[1], high, places=4)
            for bid in (round(prices[-1] * share) for share in (0.8, 0.97, 1.0, 1.04, 1.3)):
                self.page.fill("#bid", str(bid))
                expected = round(permits.chance(prices, bid) * permits.HISTORY)
                self.assertIn(f"{expected} of those {permits.HISTORY}", self.page.locator("#bid-result").inner_text())

    def test_empty_bid_asks_for_one(self):
        self.page.fill("#bid", "")
        self.assertIn("Enter a bid", self.page.locator("#bid-result").inner_text())

    def test_headline_gives_the_latest_price(self):
        prices = {c: [row["price"] for row in permits.series(permits.load(), c)] for c in ("A", "B")}
        headline = self.page.locator("#permit-headline").inner_text()
        self.assertIn(f"{prices[headline.split()[1]][-1]:,}", headline)

    def test_csv_has_every_round(self):
        self.page.locator("#permits > details summary").click()
        with self.page.expect_download() as download:
            self.page.locator("#permit-csv").click()
        lines = Path(download.value.path()).read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines) - 1, len(permits.series(permits.load(), "A")))


if __name__ == "__main__":
    unittest.main()
