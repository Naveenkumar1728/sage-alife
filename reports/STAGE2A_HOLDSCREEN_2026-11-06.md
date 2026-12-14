# Stage 2a — the 200-tail screen: target 0.45 against 0.40 (OQ-107), 6 Nov 2026

**DEV ONLY. Nothing counts; no number locked.** 2,000 points, seed 0, G = 2.0, B2 base, A6 at target 0.45 and at the base 0.40.
- **Tails:** each setting has 200 tails from 10 snapshots:
  - the 50 tails of 5 Nov (5 snapshots × 10 starts, 0–900 bins after the snapshot; for the base, half of them from 30 Oct);
  - 150 new tails, from 5 new snapshots × 30 starts (0, 100, …, 2,900 bins after the snapshot).
- **Run:** each A6 run was continued from its end, with pokes and A6 on, for 83,975 bins. A new snapshot was saved every 16,795 bins, the run's own spacing.
- **Code and data:**
  - Script: `scripts/stage2a_holdscreen_2026_11_05.py` (commit `18bc100`). Measures were declared in the script before the run (`STAGE2_SPEC.md` §17).
  - Data: `reports/stage2a_holdscreen_2026-11-06_summary.json`, a copy of `runs/stage2a_holdscreen_2026-11-05/summary.json`.

## In plain words

- **Both checks passed.** One saved tail of each setting was re-run, and each matched exactly.
- **Target 0.45 held 199 of 200 tails.** The one that went out was a slow fade (snapshot 7, start +800, quiet at bin 1,120).
- **The base (0.40) held 178 of 200.** One went out quickly: the 22-bin death of 5 Nov. The other 21 were slow fades.
- **0.45 is clearly better than 0.40.**
  - Exact test on tails: p = 0.000003.
  - Treating each snapshot as one unit, so that tails sharing a snapshot cannot inflate the evidence: p = 0.0006.
- **The base is weaker than 5 Nov suggested.**
  - Per tail it holds 89% (95% interval 84–93%), with a lifetime of about 17,000 bins (11,300–27,400).
  - That is at the rule book's "clearly not good" level (90%).
  - 5 Nov's 48 of 50 was the lucky end. The first 50 tails lost 4%, the 150 new ones 13%. That gap is itself within luck (p = 0.07).
- **0.45 holds 99.5% per tail** (95% interval 97.2–99.99%). Its lifetime is at least 71,600 bins (95% lower bound).
  - Reaching 98% needs 99,000, so 98% is **not yet shown**.
  - The best estimate is above 98%, and the low end of the interval is close.
- **Tails are effectively independent.**
  - Tails from one snapshot are no more alike than tails from different snapshots, so the effective number of independent states is 200 for both settings. The intervals above therefore need no widening.
  - The base's deaths are also spread across snapshots as luck would spread them.
  - The fragile stretches found on 5 Nov last tens of bins. Starts 100 bins apart already land in different moments.
- **Fewer deep troughs at 0.45.** A trough is the fewest points firing in any 10-bin stretch of a tail.
  - Median trough: 386 at 0.45 against 222 at 0.40.
  - Troughs below 50: 1 of 200 tails at 0.45, against 27 of 175 at 0.40.
- **Nothing is saturated:** 27% and 24% of the ceiling, against the 80% line. **The anti-cheat guard passes** in every held tail.
- **Under the rule book draft's hold rule** (129 tails per condition, pass if at most 7 go out), the chance of passing one condition:
  - 0.45 at its best estimate: about 100%;
  - 0.45 at the low end of its interval: 97%;
  - the base at 89%: 2%.

## Per setting

| | Target 0.45 | Base, target 0.40 |
|---|---|---|
| Tails held | **199 / 200** | **178 / 200** |
| Went out | 1 slow fade (bin 1,120) | 1 dies (bin 22), 21 slow fades (bins 101–1,736) |
| Per-tail hold, 95% interval (tails independent) | 0.995 (0.972 – 0.9999) | 0.89 (0.838 – 0.930) |
| Lifetime, 95% interval (bins) | 399,000 (71,600 – 15.8 million) | 17,200 (11,300 – 27,400) |
| Effective independent states | 200 (ICC −0.017) | 200 (ICC −0.025) |
| Per-tail hold with effective states | unchanged | unchanged |
| Median trough (points in the quietest 10-bin stretch) | 386.5 | 222 |
| Troughs below 50 | 1 of 200 | 27 of 175 |
| Firings per bin, continuation (83,975 bins) | 106.8 | 94.9 |
| Share of ceiling, continuation / busiest held tail | 27% / 27% | 24% / 24% |
| Guard: lowest share of points firing (last 500 bins of held tails) | 99.95% (199 tails) | 100% (154 tails) |
| Regions silent (driven or tail) | none | none |
| Mean θ/G at the continuation's end | 0.345 | 0.361 |

**Notes:**
- **"Lifetime"** assumes a constant risk per bin. The exposure is the tail bins lived before quiet: 399,120 for 0.45 and 377,681 for the base.
- **Base trough and guard counts** cover only tails that saved their firings. The 25 tails of 30 Oct saved none, so the base has 175 troughs and 154 held tails checked.

**Tails that went out, per snapshot:**

| Snapshot | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Tails | 10 | 10 | 10 | 10 | 10 | 30 | 30 | 30 | 30 | 30 |
| 0.45 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| 0.40 | 0 | 0 | 1 | 1 | 0 | 4 | 7 | 5 | 2 | 2 |

For the base, a permutation test of "the risk is the same at every snapshot" gives p = 0.31: no sign of clustering.

## Effective states (declared before the run)

- **Measure:** each tail's trough, used because it can be measured for every tail, held or not.
- **Method:**
  - A one-way ICC with snapshots as groups.
  - Design effect = 1 + (tails per snapshot − 1) × ICC, with ICC floored at 0.
  - Effective tails = tails ÷ design effect, never below the 10 snapshots.
- **Result:** the ICC is slightly below zero for both settings, so the design effect is 1 and the effective number is 200.
- **What this means:** a tail's trough depends on the moment the pokes stop, not on which snapshot it came from. This fits the 5 Nov quick-death replay, where the outcome changed between starts only 5 bins apart.
- **Snapshot medians drift a little within the 0.45 run** (304 at snapshot 1 to 420 at snapshot 10). The spread inside each snapshot is much larger than that drift.

## Comparisons

- **Share that went out** (declared):
  - Fisher's exact test, tails as independent: p = 3.3 × 10⁻⁶.
  - Exact permutation with the 10 snapshots of each setting as units (184,756 splits): difference in the share that went out −0.105, p = 0.0006.
- **Troughs** (report-only):
  - Mann-Whitney with tails as independent: p = 3.5 × 10⁻³².
  - Permutation on snapshot medians: difference 143.5 points, p = 0.00003.

## What it would take to show 98% for 0.45

To show 98% outright, the 95% lower bound of the lifetime must reach 99,000 bins. This assumes the same risk per bin.

| More tails that go out | Total tails needed | New tails | Time on 3 workers |
|---|---|---|---|
| 0 | 276 | 76 | about 25–30 min |
| 1 | 358 | 158 | about 1 h |
| 2 | 434 | 234 | about 1.25 h |

- **No new snapshots needed:** the new tails can come from later starts on the existing snapshots (3,000 bins on), since tails are effectively independent.
- **No guarantee of a clean answer:** if more tails go out, the total needed keeps rising.

## Caveats

- **One seed, one layout, 2,000 points.** Target 0.45 is untested at 5,000 and 10,000 points and on seeds 1–3. The locked test needs every layout at every size to pass.
- **Snapshots 6–10 come later in each run** (bins 167,950–251,925). Both runs stayed settled there: firing per bin within 2% of the earlier settled half.
- **The effective-state measure uses troughs, not whether a tail went out** (declared so, because going out is too rare at 0.45 to measure alikeness). The per-snapshot death counts agree with it for the base.
- **The lifetime model assumes a constant risk per bin.** The base's quiet onsets spread from bin 22 to 1,736 with no clear bunching early or late.

## Raised

**OQ-108: what to do with target 0.45.** Suggestions are in `OPEN_QUESTIONS.md` §8b.
