"""What car permits cost, how far the next price can be guessed, and what permits say about sales.

Every new car in Singapore needs a permit, sold in two bidding rounds a month.
Each forecast below is made only from rounds that came before it.
"""
import csv
import math
from collections import Counter
from pathlib import Path
from statistics import mean, median

import market

DATA = Path(__file__).resolve().parent / "data" / "sg_permit_rounds.csv"
COUNTS = DATA.with_name("sg_monthly_counts.csv")
HISTORY = 72             # past rounds whose changes set the range, about three years
FIRST_TEST = "2017-01"
BIDS = (-0.10, -0.05, -0.02, 0.02, 0.05, 0.10)   # test bids, relative to the last price
FIRST_ESTIMATE_TEST = "2024-01"
CLOSED = ("2020-04", "2020-09")                  # bidding stopped for the pandemic, then restarted
LAGS = 2                                         # a car is registered soon after its permit


def load(path=DATA):
    with open(path, encoding="utf-8", newline="") as handle:
        return [{"month": row["month"], "round": int(row["round"]), "category": row["category"],
                 **{key: int(row[key]) for key in ("permits", "bids", "price")}} for row in csv.DictReader(handle)]


def load_counts(path=COUNTS):
    """New cars registered each month, from the official count that has no makes."""
    with open(path, encoding="utf-8", newline="") as handle:
        return {row["month"]: int(row["category_a"]) + int(row["category_b"]) for row in csv.DictReader(handle)}


def series(rows, category):
    return [row for row in rows if row["category"] == category]


def quantile(values, share):
    """Linear interpolation, the same as in docs/permits.js."""
    ordered = sorted(values)
    place = share * (len(ordered) - 1)
    low = math.floor(place)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (place - low)


def changes(prices):
    """Each round's price as a multiple of the one before."""
    return [after / before for before, after in zip(prices, prices[1:])]


def next_range(prices, inside=0.8):
    moves = changes(prices)[-HISTORY:]
    edge = (1 - inside) / 2
    return prices[-1] * quantile(moves, edge), prices[-1] * quantile(moves, 1 - edge)


def chance(prices, bid):
    """Share of recent changes that would leave the next price at or below this bid."""
    moves = changes(prices)[-HISTORY:]
    return sum(prices[-1] * move <= bid for move in moves) / len(moves)


METHODS = {
    "last": lambda p: p[-1],
    "average_3": lambda p: mean(p[-3:]),
    "average_6": lambda p: mean(p[-6:]),
    "trend": lambda p: p[-1] + (p[-1] - p[-2]) / 2,
}


def test_forecasts(rows, category):
    """Forecast every round since 2017 from the rounds before it."""
    rounds = series(rows, category)
    prices = [row["price"] for row in rounds]
    tested = [i for i, row in enumerate(rounds) if row["month"] >= FIRST_TEST]
    errors = {name: [abs(method(prices[:i]) - prices[i]) for i in tested] for name, method in METHODS.items()}
    inside = 0
    told, won = [], []
    for i in tested:
        low, high = next_range(prices[:i])
        inside += low <= prices[i] <= high
        for step in BIDS:
            bid = prices[i - 1] * (1 + step)
            told.append(chance(prices[:i], bid))
            won.append(prices[i] <= bid)
    bands = []
    for low, high in ((0, 0.25), (0.25, 0.5), (0.5, 0.75), (0.75, 1.01)):
        picked = [(t, w) for t, w in zip(told, won) if low <= t < high]
        bands.append({"told": round(mean(t for t, _ in picked), 3), "won": round(mean(w for _, w in picked), 3),
                      "bids": len(picked)})
    return {"rounds": len(tested),
            "average_miss": {name: round(mean(values)) for name, values in errors.items()},
            "typical_miss_share": round(median(e / prices[i] for e, i in zip(errors["last"], tested)), 4),
            "range_covered": round(inside / len(tested), 3),
            "chance_check": bands}


def permits_by_month(rows):
    totals = Counter()
    for row in rows:
        totals[row["month"]] += row["permits"]
    return totals


def months_between(first, last):
    year, month = map(int, first.split("-"))
    found = []
    while (name := f"{year}-{month:02}") <= last:
        found.append(name)
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return found


def estimate_registrations(rows, registrations, counts):
    """Estimate monthly registrations from the permits on offer in that month and the one before.

    The weight is one number: cars registered per permit. It is fitted before 2024 and tested after.
    "later" compares the estimates with the months that were published after they were first made.
    """
    permits = permits_by_month(rows)
    counted = Counter()
    for row in registrations:
        counted[row["month"]] += row["registrations"]
    calendar = months_between(min(permits), max(permits))
    place = {month: i for i, month in enumerate(calendar)}

    def offered(month):
        return mean(permits[calendar[place[month] - lag]] for lag in range(LAGS))

    def weight(months):
        return sum(offered(m) * counted[m] for m in months) / sum(offered(m) ** 2 for m in months)

    known = [m for m in sorted(counted) if not CLOSED[0] <= m <= CLOSED[1]]
    tested = [m for m in known if m >= FIRST_ESTIMATE_TEST]
    fitted = weight([m for m in known if m < FIRST_ESTIMATE_TEST])
    year_before = {m: counted[f"{int(m[:4]) - 1}{m[4:]}"] for m in tested}
    final = weight(known)
    estimates = {m: round(final * offered(m)) for m in months_between(max(counted), max(permits))[1:]}
    later = {m: counts[m] for m in estimates if m in counts}
    return {
        "later": {"counts": later,
                  "miss": round(mean(abs(estimates[m] - n) / n for m, n in later.items()), 3),
                  "miss_same_month_last_year": round(mean(abs(counts[f"{int(m[:4]) - 1}{m[4:]}"] - n) / n
                                                          for m, n in later.items()), 3),
                  "estimated": sum(estimates[m] for m in later), "actual": sum(later.values())},
        "test_months": len(tested),
        "miss": round(mean(abs(fitted * offered(m) - counted[m]) / counted[m] for m in tested), 3),
        "miss_same_month_last_year": round(mean(abs(year_before[m] - counted[m]) / counted[m] for m in tested), 3),
        "test_total": round(sum(fitted * offered(m) for m in tested)),
        "test_actual": sum(counted[m] for m in tested),
        "per_permit": round(final, 3),
        "estimates": estimates,
    }


def for_browser(rows, registrations, counts):
    names = {}
    for category in ("A", "B"):
        rounds = series(rows, category)
        names[category] = {key: [row[key] for row in rounds] for key in ("price", "permits", "bids")}
        names[category]["test"] = test_forecasts(rows, category)
    labels = [f"{row['month']} round {row['round']}" for row in series(rows, "A")]
    if labels != [f"{row['month']} round {row['round']}" for row in series(rows, "B")]:
        raise ValueError("Categories A and B do not cover the same rounds")
    return {"labels": labels, "history": HISTORY, **names, "sales": estimate_registrations(rows, registrations, counts)}


if __name__ == "__main__":
    data = load()
    for name in ("A", "B"):
        rounds = series(data, name)
        prices = [row["price"] for row in rounds]
        low, high = next_range(prices)
        print(f"Category {name}: last price ${prices[-1]:,} in {rounds[-1]['month']}, next 80% range ${low:,.0f} to ${high:,.0f}")
        print("  ", test_forecasts(data, name))
    print("Registrations:", estimate_registrations(data, market.load(), load_counts()))
