# Automobile Sales Dashboard

Singapore car permit prices, new car registrations and a sample dealer workbook, with a tested answer to one practical question: would this bid be enough next time?

**[Open the live dashboard](https://automobile-sales-dashboard-iota.vercel.app)**

![Permit prices tab: Category B fell 30% in one round, with a chart and a bid checker](images/permits.png)

## What it shows

**Permit prices.** Every new car in Singapore needs a permit (a COE), sold in two bidding rounds a month. The page covers all 402 rounds from January 2010 to December 2026.

- Category B, for larger cars, fell 30% to S$90,001 in the last round of 2026.
- Enter a bid and see how likely it is to be enough in the next round.
- Singapore registered 52,381 new cars in 2025, 23% more than in 2024. Permits on offer suggest about 56,000 in 2026.

**New car market.** All 545,462 new cars registered in Singapore from January 2016 to May 2025.

- Electric cars rose from 18% of registrations in 2023 to 41% in January to May 2025.
- BYD registered 3,827 cars in January to May 2025, ahead of Toyota's 2,718. Toyota and Honda led in 2016.
- SUVs grew from 32% of registrations in 2016 to 51% in 2024. Sedans fell from 37% to 24%.

**Classic car dealer.** 457 sales in a sample workbook, from 2012 to 2015.

- 98 cars, about one in five, sold for less than the car, delivery, parts and labour cost. They lost 1.67 million in total, against an overall margin of 10.24 million.
- 87 of those 98 were priced below what the dealer paid for the car alone. Workshop and delivery costs explain only 11.
- Jaguar had the most sales (129) but kept only 18% of its sales value, against 42% for Rolls Royce.
- TVR lost money overall. 9 of its 14 cars sold at a loss.

If the workbook described a real dealer, three actions would follow: check full cost before agreeing a price, review what the dealer pays for Jaguars, and stop buying TVRs unless the price improves.

You can filter the charts, compare up to three makes over time, and download the numbers as CSV. It works on a phone, with a keyboard and in dark mode.

## How well do the forecasts work?

Every round since 2017 was forecast using only the rounds before it (234 rounds for each category).

| Guess for the next price | Average miss, Category A | Average miss, Category B |
|---|---:|---:|
| **Same as the last price** | S$2,968 | S$3,832 |
| Average of the last 3 | S$3,396 | S$4,464 |
| Last price plus half its last change | S$3,467 | S$4,267 |
| Average of the last 6 | S$4,098 | S$5,339 |

Nothing tried beat "no change", so the page does not claim to know the next price. It gives a range and a chance, taken from the last 72 price moves:

- The 80% range held the real price 79% of the time in Category A and 80% in Category B.
- Test bids given a 63% chance on average were enough 64% of the time. The largest gap in any group was 4 points.

The estimate of new cars was fitted before 2024 and tested on the 17 months after. It missed by 14% a month on average, against 27% for using the same month a year earlier.

A later official count then gave a second test. The estimates for June 2025 to January 2026 had been published here before those months were added. They came to 36,811 cars, and 37,366 were registered. Single months missed by 9% on average, against 18% for the year before. The worst was December 2025, which was 26% too low.

## Run it

Open `docs/index.html` in a browser. Nothing needs installing.

To rebuild the data or run the checks:

```bash
pip install -r requirements-dev.txt
python fetch_permits.py                    # get the latest bidding rounds
python fetch_monthly_counts.py             # get the latest monthly count of new cars
python generate_dashboard_data.py          # rebuild docs/data.js
python permits.py                          # the forecast tests above
python analyze.py                          # dealer totals from SQL
python market.py                           # registration totals
python -m unittest discover -s tests -v    # needs Google Chrome
```

`python fetch_registrations.py` downloads the registrations again. If the source adds months, the known totals in the tests need updating.

## How it is built

| File | Job |
|---|---|
| `fetch_registrations.py` | Downloads and cleans the registrations |
| `fetch_permits.py`, `permits.py` | Download the bidding rounds, make the forecasts and test them |
| `fetch_monthly_counts.py` | Downloads the monthly count of new cars, which has no makes but runs to January 2026 |
| `market.py` | Totals them and prepares them for the browser |
| `analyze.py` | Validates the dealer workbook and totals it with SQLite |
| `docs/` | The dashboard, in plain JavaScript and SVG |
| `tests/` | Data checks, and a Chrome test that compares the page with the Python totals |

## Limits

- The chance for a bid assumes prices keep moving as they did in the last 72 rounds. A rule change or a jump in permits can break that. It is not advice on what to bid.
- The new car estimate is smoother than real sales. It misses the peaks each December.
- A registration is a car put on the road, which is close to a sale but not the same.
- Singapore limits new cars through a quota, so its totals do not describe demand elsewhere.
- Electric cars are only reported separately for full years from 2023, so the electric share starts there.
- The dealer workbook's origin and currency are unknown. Margin leaves out overheads and tax. The discount column is not subtracted, because the workbook does not say whether prices already include it.

Sources, licence and column meanings are in [data/SOURCES.md](data/SOURCES.md). An earlier version included a Power BI file and screenshots that showed office supplies rather than cars. They were removed and remain in the Git history.
