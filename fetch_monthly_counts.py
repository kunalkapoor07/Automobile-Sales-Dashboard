"""Download the monthly count of new cars, which runs later than the count by make.

Source: Land Transport Authority, "New Registration Of Motor Vehicles Under Vehicle
Quota System, Monthly", data.gov.sg. It has no makes, fuels or body types.
Run this to refresh data/sg_monthly_counts.csv, then rebuild the dashboard data.
"""
import csv
import json
import urllib.request
from pathlib import Path

RESOURCE = "d_529752a3d78beb78bd4f38e3be37f1b6"
URL = f"https://data.gov.sg/api/action/datastore_search?resource_id={RESOURCE}&limit=100"
OUTPUT = Path(__file__).resolve().parent / "data" / "sg_monthly_counts.csv"
ROWS = ("Category A: Cars", "Category B: Cars")
FIRST = "2016-01"                                # where the count by make starts
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def compact(records):
    """Turn columns such as "2026Jan" into rows of (month, category A, category B)."""
    found = {record["DataSeries"].strip(): record for record in records}
    first, second = (found[name] for name in ROWS)
    rows = []
    for column in first:
        if column[:4].isdigit() and column[4:] in MONTHS:
            month = f"{column[:4]}-{MONTHS.index(column[4:]) + 1:02}"
            if month >= FIRST:
                rows.append((month, int(first[column]), int(second[column])))
    return sorted(rows)


if __name__ == "__main__":
    with urllib.request.urlopen(URL, timeout=60) as response:
        saved = compact(json.load(response)["result"]["records"])
    with open(OUTPUT, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("month", "category_a", "category_b"))
        writer.writerows(saved)
    print(f"Saved {len(saved)} months, {saved[0][0]} to {saved[-1][0]}")
