# Automobile Sales Dashboard

An interactive dashboard about car sales, built from published registration data and a sample dealer workbook.

**[Open the live dashboard](https://kunalkapoor07.github.io/Automobile-Sales-Dashboard/)**

![New car market tab, comparing BYD and Toyota by month](images/market.png)

## What it shows

**New car market.** All 545,462 new cars registered in Singapore from January 2016 to May 2025.

- Electric cars rose from 18% of registrations in 2023 to 41% in January to May 2025.
- BYD registered 3,827 cars in January to May 2025, ahead of Toyota's 2,718. Toyota and Honda led in 2016.
- SUVs grew from 32% of registrations in 2016 to 51% in 2024. Sedans fell from 37% to 24%.

**Classic car dealer.** 457 sales in a sample workbook, from 2012 to 2015.

- 98 cars, about one in five, sold for less than the car, delivery, parts and labour cost. They lost 1.67 million in total, against an overall margin of 10.24 million.
- Jaguar had the most sales (129) but kept only 18% of its sales value, against 42% for Rolls Royce.
- TVR lost money overall. 9 of its 14 cars sold at a loss.

If the workbook described a real dealer, three actions would follow: check full cost before agreeing a price, review what the dealer pays for Jaguars, and stop buying TVRs unless the price improves.

You can filter both tabs, compare up to three makes over time, and download the numbers as CSV. It works on a phone, with a keyboard and in dark mode.

## Run it

Open `docs/index.html` in a browser. Nothing needs installing.

To rebuild the data or run the checks:

```bash
pip install -r requirements-dev.txt
python generate_dashboard_data.py          # rebuild docs/data.js
python analyze.py                          # dealer totals from SQL
python market.py                           # registration totals
python -m unittest discover -s tests -v    # needs Google Chrome
```

`python fetch_registrations.py` downloads the latest registrations. The known totals in the tests then need updating.

## How it is built

| File | Job |
|---|---|
| `fetch_registrations.py` | Downloads and cleans the registrations |
| `market.py` | Totals them and prepares them for the browser |
| `analyze.py` | Validates the dealer workbook and totals it with SQLite |
| `docs/` | The dashboard, in plain JavaScript and SVG |
| `tests/` | Data checks, and a Chrome test that compares the page with the Python totals |

## Limits

- A registration is a car put on the road, which is close to a sale but not the same.
- Singapore limits new cars through a quota, so its totals do not describe demand elsewhere.
- Electric cars are only reported separately for full years from 2023, so the electric share starts there.
- The dealer workbook's origin and currency are unknown. Margin leaves out overheads and tax. The discount column is not subtracted, because the workbook does not say whether prices already include it.

Sources, licence and column meanings are in [data/SOURCES.md](data/SOURCES.md). An earlier version included a Power BI file and screenshots that showed office supplies rather than cars. They were removed and remain in the Git history.
