# Automobile Sales Dashboard

A Power BI business intelligence portfolio project analyzing automobile sales by make, country, time period and vehicle type. The original PBIX, datasets, PDF report and screenshots are preserved. A new standalone SQL-backed Python analysis makes the key workbook metrics reproducible without Power BI Desktop.

## Assets

- [Power BI dashboard](Automobile_PowerBI_Project.pbix)
- [Project report](Project-3%28Automobile%20Dashboard%20Analysis%29%20%282%29.pdf)
- [Original workbook](Automobile%20_Project_Dashboard_Datasets%20%281%29.xlsx)
- [Secondary workbook](Sales_Analysis_Dashboard_Datasets%20%284%29.xlsx)
- [Dashboard screenshots](#preview)

## Reproduce the sales summary

```bash
pip install -r requirements.txt
python analyze.py --output summary.json
python -m unittest discover -s tests -v
```

The script reads the Automobile sheet, validates numeric fields and dates, aggregates SQL results by make, country, month and vehicle type, and excludes client names from its outputs. An alternative compatible workbook can be given using `--input`.

### Verified workbook findings

| Metric | Result |
|---|---:|
| Valid records | 457 |
| Recorded sale price total | 31,697,940 |
| Recorded cost total | 20,409,895 |
| Sale price minus cost | 11,288,045 |
| Recorded discount total | 225,295.02 |
| Highest recorded sale-price make | Aston Martin (10,686,040) |
| Highest recorded sale-price country | United Kingdom (15,725,000) |

Figures use the workbook's recorded monetary units. The currency, process by which discounts affect sale prices, and whether costs include all expenses are not independently verified. The difference between recorded sale price and cost is a **proxy**, not accounting profit. Records are not presumed to be unique customers or invoices. The secondary workbook is not included in these metrics.

## Preview

![Original dashboard screenshot](Screenshot%202026-04-02%20155910.png)

[Additional screenshot 1](Screenshot%202026-04-02%20155923.png) · [Screenshot 2](Screenshot%202026-04-02%20160021.png) · [Screenshot 3](Screenshot%202026-04-02%20160038.png) · [Screenshot 4](Screenshot%202026-04-02%20160054.png)

## Implementation and scope

Original dashboard: Power BI Desktop, DAX, Power Query, Excel. New reproducible analysis: Python 3, openpyxl and SQLite. The original PBIX was not modified or independently executed by this update. Forecasting, row-level security, and live reporting remain future work pending data-model and business validation.

## Browser-based interactive demo

[Open GitHub Pages demo (after Pages publication)](https://kunalkapoor07.github.io/Automobile-Sales-Dashboard/). No account or external provider required. Open `docs/index.html` directly for an offline copy, or serve `docs/` with `python -m http.server --directory docs 8000`.

The dashboard uses aggregated output of the existing reproducible SQL analysis. It includes measure/group controls, an accessible table, CSV export and responsive layout. Refresh the checked-in aggregate data with `python generate_dashboard_data.py` after source data changes. No raw client rows are published.
