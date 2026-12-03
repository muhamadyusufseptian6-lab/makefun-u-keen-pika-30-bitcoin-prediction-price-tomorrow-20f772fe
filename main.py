"""Bitcoin Prediction Price Tomorrow — make.fun entry.

Writes one short Bitcoin price forecast for the close of the day after
entries close (Sunday 6 December 2026) to /output/entry.txt.

The forecast is a fixed, researched call, not a live fetch: the grading
sandbox has no network, so the entry ships the number and the reasoning
as text. The call was formed on Thursday 3 December 2026 at ~23:56 WIB
from live market data (CoinGecko + CoinPaprika, cross-checked):

  * Bitcoin ~$54,200, down ~9% in 24h from ~$60,700.
  * Intraday low ~$51,289 (13:00 UTC), bounce to ~$54,500 (16:00 UTC).
  * The $51,289 low held and buyers stepped in; $60,000 is now resistance.

The call: the panic low holds, dip-buyers carry price modestly higher
into the weekend close at $55,500. The falsifier is named in the text:
a break of $51,289 sends it to $48,000 fast.

Stdlib only, deterministic, exit 0.
"""

import os
import sys

ENTRY_TEXT = (
    "Bitcoin closes Sunday 6 December at $55,500. "
    "Thursday's 9% flush to $51,289 found buyers and bounced to "
    "$54,500, so the panic low holds and dip-buyers carry it $1,300 "
    "higher into the weekend. "
    "Wrong if $51,289 breaks \u2014 then $48,000 comes fast."
)


def main() -> int:
    if not 1 <= len(ENTRY_TEXT) <= 280 or not ENTRY_TEXT.strip():
        print("entry text fails the 1-280 char gate", file=sys.stderr)
        return 1
    output_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(ENTRY_TEXT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
