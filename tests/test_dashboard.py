"""Open the page in Chrome and compare it with the Python totals."""
import unittest
from pathlib import Path

from playwright.sync_api import sync_playwright

import analyze
import market

PAGE = (Path(__file__).resolve().parents[1] / "docs" / "index.html").as_uri()


class Dashboard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch(channel="chrome")

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()

    def setUp(self):
        self.errors = []
        self.page = self.browser.new_page(viewport={"width": 390, "height": 800})
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.page.goto(PAGE)

    def tearDown(self):
        overflow = self.page.evaluate("document.documentElement.scrollWidth - innerWidth")
        self.page.close()
        self.assertEqual(self.errors, [])
        self.assertLessEqual(overflow, 0, "the page scrolls sideways on a phone")

    def figure(self, area, number=0):
        return self.page.locator(f"#{area}-figures dd").nth(number).inner_text()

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


if __name__ == "__main__":
    unittest.main()
