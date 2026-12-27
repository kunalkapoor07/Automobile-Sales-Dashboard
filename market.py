"""Summaries of the Singapore registrations, used to check the dashboard."""
import csv
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data" / "sg_car_registrations.csv"
# Electric cars were counted inside "Others" until 2022, so earlier shares would be wrong.
FIRST_FULL_FUEL_YEAR = 2023


def load(path=DATA):
    with open(path, encoding="utf-8", newline="") as handle:
        return [{**row, "registrations": int(row["registrations"])} for row in csv.DictReader(handle)]


def by_year(rows):
    totals = Counter()
    for row in rows:
        totals[int(row["month"][:4])] += row["registrations"]
    return dict(sorted(totals.items()))


def electric_share(rows):
    electric, everything = Counter(), Counter()
    for row in rows:
        year = int(row["month"][:4])
        if year >= FIRST_FULL_FUEL_YEAR:
            everything[year] += row["registrations"]
            electric[year] += row["registrations"] * (row["fuel"] == "Electric")
    return {year: electric[year] / everything[year] for year in sorted(everything)}


def top_makes(rows, year, limit=5):
    totals = Counter()
    for row in rows:
        if row["month"].startswith(str(year)):
            totals[row["make"]] += row["registrations"]
    return totals.most_common(limit)


def for_browser(rows):
    """Flat integers with lookup lists: small to download and quick to filter."""
    lists = {name: sorted({row[name] for row in rows}) for name in ("month", "make", "fuel", "body")}
    index = {name: {value: i for i, value in enumerate(values)} for name, values in lists.items()}
    flat = []
    for row in rows:
        flat += [index[name][row[name]] for name in ("month", "make", "fuel", "body")] + [row["registrations"]]
    return {**lists, "rows": flat}


if __name__ == "__main__":
    data = load()
    years = by_year(data)
    print("Registrations by year:", years)
    print("Electric share:", {year: f"{share:.1%}" for year, share in electric_share(data).items()})
    for year in (min(years), max(years)):
        print(f"Top makes in {year}:", top_makes(data, year))
    print("Latest month:", max(row["month"] for row in data))
