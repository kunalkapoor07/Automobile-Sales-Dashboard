"""Write docs/data.js from the two saved datasets."""
import json
from pathlib import Path

import analyze
import market

OUTPUT = Path(__file__).resolve().parent / "docs" / "data.js"


def build():
    sales, _ = analyze.read_sales()
    return {"market": market.for_browser(market.load()), "classic": sales}


if __name__ == "__main__":
    text = json.dumps(build(), ensure_ascii=True, separators=(",", ":"), allow_nan=False)
    OUTPUT.write_text(f"const DATA = {text};\n", encoding="utf-8")
