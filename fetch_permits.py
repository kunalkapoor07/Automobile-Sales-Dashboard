"""Download Singapore's car permit (COE) bidding results and save the car categories.

Source: Land Transport Authority, "COE Bidding Results / Prices", data.gov.sg.
Run this to refresh data/sg_permit_rounds.csv, then rebuild the dashboard data.
"""
import csv
import json
import urllib.request
from pathlib import Path

RESOURCE = "d_69b3380ad7e51aff3a7dcc84eba52b8a"
URL = f"https://data.gov.sg/api/action/datastore_search?resource_id={RESOURCE}&limit=10000"
OUTPUT = Path(__file__).resolve().parent / "data" / "sg_permit_rounds.csv"
# A and B are for cars. E can be used for any vehicle but a motorcycle, and mostly goes to cars.
CATEGORIES = ("A", "B", "E")
COLUMNS = ("month", "round", "category", "permits", "bids", "price")


def number(value):
    return int(str(value).replace(",", ""))


def compact(records):
    rows = []
    for record in records:
        category = record["vehicle_class"].removeprefix("Category ")
        if category in CATEGORIES:
            row = (record["month"], number(record["bidding_no"]), category,
                   number(record["quota"]), number(record["bids_received"]), number(record["premium"]))
            if min(row[3:]) <= 0:
                raise ValueError(f"Unexpected value in {record}")
            rows.append(row)
    if len({row[:3] for row in rows}) != len(rows):
        raise ValueError("The source repeats a bidding round")
    return sorted(rows)


def download():
    with urllib.request.urlopen(URL, timeout=60) as response:
        result = json.load(response)["result"]
    if len(result["records"]) != result["total"]:
        raise RuntimeError(f"Expected {result['total']} records, received {len(result['records'])}")
    return result["records"]


if __name__ == "__main__":
    saved = compact(download())
    with open(OUTPUT, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(COLUMNS)
        writer.writerows(saved)
    print(f"Saved {len(saved):,} rows, {saved[0][0]} to {saved[-1][0]}")
