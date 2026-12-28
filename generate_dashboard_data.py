"""Write docs/data.js from the four saved datasets."""
import json
from pathlib import Path

import analyze
import market
import permits

OUTPUT = Path(__file__).resolve().parent / "docs" / "data.js"


def build():
    sales, _ = analyze.read_sales()
    registrations = market.load()
    return {"market": market.for_browser(registrations), "classic": sales,
            "permits": permits.for_browser(permits.load(), registrations, permits.load_counts())}


if __name__ == "__main__":
    text = json.dumps(build(), ensure_ascii=True, separators=(",", ":"), allow_nan=False)
    OUTPUT.write_text(f"const DATA = {text};\n", encoding="utf-8")
