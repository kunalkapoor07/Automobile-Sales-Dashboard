"""Download Singapore's monthly new car registrations and save a compact copy.

Source: Land Transport Authority, "Monthly New Registration of Cars by Make",
data.gov.sg. Run this only to refresh data/sg_car_registrations.csv; the
dashboard and the tests use the saved copy.
"""
import argparse
import csv
import json
import time
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

RESOURCE = "d_d3f4d708e1d0a37b4365414e2fad3a07"
API = "https://data.gov.sg/api/action/datastore_search"
PAGE = 10_000
OUTPUT = Path(__file__).resolve().parent / "data" / "sg_car_registrations.csv"

# The source spells a few makes in more than one way or in capitals only.
MAKES = {"B.M.W.": "BMW", "M.G.": "MG", "MERCEDES BENZ": "Mercedes-Benz", "ROLLS ROYCE": "Rolls-Royce",
         "MCLAREN": "McLaren", "RANGE ROVER": "Land Rover", "ITALDESIGN-GIUGIARO SPA": "Italdesign"}
CAPITALS = {"BYD", "GAC", "RUF", "SEAT", "MINI", "XPENG", "KIA"}
BODIES = {"Coupe/ Convertible": "Coupe or convertible", "Hatchback": "Hatchback", "Sedan": "Sedan",
          "Sports Utility Vehicle": "SUV", "Station-wagon": "MPV or station wagon",
          "Multi-purpose Vehicle": "MPV or station wagon",
          "Multi-purpose Vehicle/Station-wagon": "MPV or station wagon"}
FUELS = {"Petrol": "Petrol", "Diesel": "Diesel", "Electric": "Electric", "Others": "Not split out",
         "Petrol-Electric": "Hybrid", "Petrol-Electric (Plug-In)": "Hybrid",
         "Diesel-Electric": "Hybrid", "Diesel-Electric (Plug-In)": "Hybrid"}


def clean_make(raw):
    name = " ".join(raw.upper().split())
    return MAKES.get(name) or (name if name in CAPITALS else name.title())


def compact(records):
    """Add up importer types and drop the empty combinations the source lists."""
    totals = Counter()
    for record in records:
        count = int(float(record["number"] or 0))
        if count < 0:
            raise ValueError(f"Negative count in {record}")
        if count:
            totals[(record["month"], clean_make(record["make"]), FUELS[record["fuel_type"]],
                    BODIES[record["vehicle_type"]])] += count
    return sorted((*key, count) for key, count in totals.items())


def download():
    records, total = [], 1
    while len(records) < total:
        url = f"{API}?resource_id={RESOURCE}&limit={PAGE}&offset={len(records)}"
        for attempt in range(4):
            try:
                with urllib.request.urlopen(url, timeout=60) as response:
                    result = json.load(response)["result"]
                break
            except (urllib.error.URLError, KeyError):
                if attempt == 3:
                    raise
                time.sleep(5 * (attempt + 1))
        if not result["records"]:
            raise RuntimeError(f"Expected {total} records, received {len(records)}")
        records += result["records"]
        total = result["total"]
        time.sleep(1)
    return records


def save(rows, path=OUTPUT):
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["month", "make", "fuel", "body", "registrations"])
        writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from-json", type=Path, help="use records already saved from the API")
    args = parser.parse_args()
    source = json.loads(args.from_json.read_text()) if args.from_json else download()
    saved = compact(source)
    save(saved)
    print(f"Saved {len(saved):,} rows, {sum(row[-1] for row in saved):,} registrations, "
          f"{saved[0][0]} to {saved[-1][0]}")
