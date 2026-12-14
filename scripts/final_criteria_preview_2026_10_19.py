"""How the existing pilot data (seed 0) classify under the final criteria (§15.3 U1, U2).

    python scripts/final_criteria_preview_2026_10_19.py

Reads reports/finescan_2026-10-16_summary.json (network-quiet onsets of every
Pilot A2 and fine-scan run, all activity counted, as §15.3 U1 requires) and
classifies each run with the frozen passive fade times (40 bins at N0 = 2,000,
53 at 5,000). The pilots' tails were 1,000 bins, not Phase C's 2,000. Report only.
"""

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from sage import measure  # noqa: E402

FADE = {2000: 40, 5000: 53}  # §15.3 U2

rows = json.loads((REPO / "reports" / "finescan_2026-10-16_summary.json").read_text(encoding="utf-8"))["rows"]
seen = {}
for r in rows:  # fine-scan rows come first in the file for duplicate runs
    seen.setdefault((r["n0"], r["G"]), r)
for n0 in (2000, 5000):
    line = []
    for (n, g), r in sorted(seen.items()):
        if n != n0:
            continue
        c = "saturated" if r["saturated"] else measure.classify_tail(r["network_quiet_onset_bins"], FADE[n0])
        line.append(f"{g:g}:{c}({r['network_quiet_onset_bins']})")
    print(f"N0={n0}: " + "  ".join(line))
