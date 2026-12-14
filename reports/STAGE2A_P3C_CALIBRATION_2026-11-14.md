# Stage 2a P3c calibration: same-start twins (14 Nov 2026)

**Dev check, never counts.** Approved by the author on 14 Nov (option C, step 1 only). **Stage 2a stays FAIL.** No rule or verdict changed. Nothing was built beyond this check and this proposal.

## In plain words

- **The question:** three runs started from exactly the same state, differing only in when and where the random pokes land. How many points does P3c flag between them?
- **The answer:** 105, 110 and 112 of 2,000. That's about 5.4% of points, close to the 5% the 126 limit assumed. All three twin pairs would have passed.
- **What it means for the 2a FAIL:** run-to-run chaos alone does **not** explain it, at least on this layout and at this start. In Stage 2a, different starts flagged more than twins do:
  - about 1.2–1.6 times as many in the close pairs (126–174);
  - about 3.5 times as many for G 1.00 against G 2.00 (359–392).
- **The gap between twins is flat.** Point by point, twins differ by about 0.37% in θ/G. That level is already reached at the first hold stop (1.79 τ_θ) and doesn't change after. Between different starts in 2a, the gap at the end of the run was still 0.5–1.1%, and still shrinking.
- **So the two remaining readings both survive:** a lasting memory of the start, or settling that wasn't finished. Chaos sets a floor (0.37%), but the 2a starts were still above it.
- **A caution about the P3c formula itself:** even between twins, it flags more and more points as the run settles (162 → 427 over closer-spaced stops). Its allowance comes from how much each point drifts between stops, not from run-to-run noise. At the 5 declared burst stops it happened to come out near 5%. Any follow-up should judge P3c **against twins measured at the same stops**, not against a fixed number.
- **Limits:** this is one layout (0, not one of 1–3), one start (G 1.45) and 3 twins. The 3 pairs share runs, so they aren't independent. Twins from G 1.00, the start that settled least, weren't measured.

## 1. What ran

| Item | Value |
|---|---|
| Layout | 0 (the dev layout), 2,000 points |
| Physics | the locked A6 + B2 numbers (`sage/stage2a_lock.py`) |
| Start | G 1.45, the middle start; it appears in two of the three 2a pairs |
| Twins | poke seeds a 1,000,003, b 2,000,006, c 3,000,009; the poke seed controls only when and where pokes land, so nothing else differs |
| Length and stops | as in a 2a run: 293,913 bins (3.5 τ_θ); the settled half from bin 146,956; 43 hold stops; P3c at hold stops 9, 17, 26, 34, 43 |
| Code | `scripts/stage2a_calib_2026_11_14.py`, run from a pinned copy at commit `a8f596b` (`~/sage-calib`); output `runs/stage2a_calib/` there (707 MB, git-ignored), results in `calibration.json` |
| Time | 14:01 to 17:37, 3.57–3.58 h per twin, 3 at once; no interruptions |

Mean firing in the settled half is 106.4–106.5 events per bin in all three twins. The network-wide behaviour is the same; only the point-by-point pattern differs.

## 2. Results next to the 2a numbers

**P3c flags (limit 126 of 2,000):**

| Comparison | Flagged |
|---|---|
| **Twins, same start (layout 0, G 1.45)** | **110 (a vs b), 105 (a vs c), 112 (b vs c)** |
| 2a, 1.00 vs 1.45 (layouts 1, 2, 3) | 131, 126, 146 |
| 2a, 1.45 vs 2.00 | 149, 157, 174 |
| 2a, 1.00 vs 2.00 | 386, 359, 392 |

**Gap between the two runs:** the mean point-by-point |Δ log θ/G|.

| Comparison | First hold stop (1.79 τ_θ) | Last hold stop (3.5 τ_θ) | Fitted floor |
|---|---|---|---|
| **Twins** | **0.36–0.37%** | **0.36–0.38%** | **about 0.37% (flat; nothing to fit a decay to)** |
| 2a, 1.45 vs 2.00 | 1.5% | 0.5% | about 0.45% |
| 2a, 1.00 vs 1.45 | 2.7% | 0.7% | (between) |
| 2a, 1.00 vs 2.00 | 4.1–4.2% | 1.0–1.1% | about 0.8% |

Some notes on the gap:
- The signed gap between twins (does one run sit systematically low?) is under 0.1% throughout, so there's no one-sided offset.
- Each point's threshold varies across the 43 stops with a median sd of 1.3% in log θ in every twin.
- The fit for a vs b came out degenerate because the gap is flat. The other two pairs give floors of 0.370% and 0.376%.

**P3c over closer-spaced stops** (5 stops spaced 4 hold stops apart, span about 0.65 τ_θ), the same sliding windows as 2a report §4:

| Window ends at (τ_θ) | 2.44 | 2.69 | 2.93 | 3.17 | 3.42 |
|---|---|---|---|---|---|
| Twins (3 pairs) | 162–180 | 225–245 | 279–302 | 334–360 | 411–427 |
| 2a, between starts | 600–1,700 over the same windows | | | | |

Even between twins, the count rises steadily as the run settles. The gap stays flat, but each point's own wobble between nearby stops keeps shrinking, so the formula's allowance shrinks too. The 2a counts over the same windows are still far above the twins'.

## 3. Reading (exploratory, never pass/fail)

1. **Chaos is not enough to explain the 2a FAIL.** Twins sit near the 5% the limit assumed. Different starts sat above it, most for the pair furthest apart. The 11 Nov hypothesis (§4a of the 2a run report) isn't supported by this check.
2. **Chaos still matters.** Twins never become identical. A floor of about 0.37% per point appears by 1.79 τ_θ and stays. Any "same state" test has to allow that much.
3. **Between starts, the gap was still above the twin floor at the end:** by 1.4× (1.45 vs 2.00) to 3× (1.00 vs 2.00). This data can't separate a lasting memory from slower settling. A longer run, or twins at G 1.00, could.
4. **The P3c formula depends on the stage of the run and on how far apart the stops are**, even when the true difference is only chaos. A fixed limit is therefore fragile. Comparing against twins measured at the same stops cancels that dependence.

## 4. Proposal: the follow-up lock (for the author; nothing built)

The label on everything: **"designed after the 2a FAIL; 2a stays FAIL"**. It is reported beside 2a, never instead of it. Recommended options are listed first.

| # | Item | Options |
|---|---|---|
| 1 | **Question and label** | "Do different starts reach the same per-point state, beyond what same-start twins differ by?" Label as above. |
| 2 | **Layouts and poke seeds** | (a) fresh seeds 20, 21, 22, never used before, with poke seed = seed + 1,000,003 and twin seeds as in this check; (b) seeds 4–6 (built in geometry tests, never run); (c) layouts 1–3 again (cheaper to compare with 2a, but already seen). |
| 3 | **Starts** | (a) G 1.00 / 1.45 / 2.00 as in 2a; (b) G 1.00 and 2.00 only (the furthest pair, and fewer runs). |
| 4 | **Physics** | Exactly the locked A6 + B2 numbers. No choice. |
| 5 | **Size** | 2,000 points. |
| 6 | **Run length and settled stretch** | (a) 5 τ_θ, settled = the second half (gives G 1.00 more time; the 2a decay time was 0.6–0.7 τ_θ); (b) 3.5 τ_θ as in 2a (cheapest, and the twins here are already flat by then); (c) 7 τ_θ. |
| 7 | **Moments sampled** | (a) the 5 burst stops at the same relative places as 2a (9, 17, 26, 34, 43 of 43 in the settled half), the same for starts and twins; (b) 10 stops, which gives a steadier per-point mean but a stricter formula. |
| 8 | **P3c formula or replacement** | See §5. |
| 9 | **Twins and how they're used** | (a) on every layout, 2 extra twins at one start (G 1.45), which gives 3 twin pairs per layout and sets that layout's own limit; (b) 1 extra twin at G 1.00 and 1 at G 2.00 per layout, which covers the extremes but gives only 2 pairs, each at its own start; (c) the twins from this check only (layout 0), so no extra runs, but the limit comes from a different layout. |
| 10 | **How layouts combine** | As 2a §6: a layout fails if any pair fails; the follow-up fails if all 3 layouts fail; passes if all pass; otherwise inconclusive. |
| 11 | **Reported only** | The gap curves and floors, signed gaps, sliding-window counts, network-wide θ and m_direct, drift at the end, which points are flagged and whether they're the same points across layouts. |
| 12 | **Commit and resuming** | Run from a pinned worktree as today. Refuse a dirty tree or a changed commit; checkpoint every 10,000 bins; Ctrl+C is safe. |
| 13 | **Cost** | See §6. |

## 5. Options for P3c: its formula, or a replacement

1. **Twin-referenced count (recommended).** Keep the per-point P3c formula, at the same stops. Replace the fixed 126 with the layout's own twins: a pair of starts passes if its flag count is no more than the **largest flag count among that layout's twin pairs**.
   - This cancels the formula's dependence on run stage and stop spacing.
   - It's easy to explain.
   - Weakness: with only 3 twin pairs, the "largest" moves around. Today that would have been 112, a slightly *stricter* limit than 126.
2. **Twin-referenced gap.** Drop the per-point flag count. Pass if the mean point-by-point gap between starts, averaged over the sampled stops, is no more than the largest twin gap on that layout × (1 + m), with m declared in advance (for example 0.25).
   - It measures "how different", not "how many points cross a line", and it's barely affected by stop spacing.
   - Weakness: m is a new number to declare.
3. **Signed (one-sided) memory test.** Pass if the mean signed gap (lower start minus higher start, in log θ/G) lies within the range seen between twins.
   - It tests the specific "memory of the start" idea: the lower start sitting systematically low. That was 2.2% → 0.1% in 2a.
   - Weakness: it misses a memory that is a point-by-point pattern rather than an offset. That's what 2a mostly showed at the end, so I'd use this as a second test alongside 1 or 2, not alone.

## 6. Time cost

Today's measured speed: 3 runs of 3.5 τ_θ at once take 3.6 h. Hours below include the ×1.5 margin, 3 workers, and no other heavy jobs (no [another project] at the same time).

| Plan | Runs | Rounds of 3 | 3.5 τ_θ | 5 τ_θ | 7 τ_θ |
|---|---|---|---|---|---|
| 3 layouts × 3 starts, plus 2 twins per layout (twins (a), recommended) | 15 | 5 | 27 h | 39 h | 54 h |
| 3 layouts × 3 starts, plus 1 twin per layout (only 1 twin pair per layout) | 12 | 4 | 22 h | 31 h | 43 h |
| 3 layouts × 2 starts (G 1.00, 2.00), plus 2 twins | 12 | 4 | 22 h | 31 h | 43 h |
| Twins from this check only (option (c)) | 9 | 3 | 16 h | 23 h | 32 h |

The analysis afterwards takes minutes. Disk: about 0.24 GB per run (C: has 17 GB free). For example, 15 runs at 5 τ_θ need about 5 GB.

**My recommendation:** layouts 20–22, starts 1.00 / 1.45 / 2.00, 5 τ_θ, 2 twins per layout at G 1.45, P3c option 1 with option 3 reported. That's about 39 laptop hours, in daytime blocks across 4–5 days, resumable.

## 7. Luck-fail rate of the twin-referenced P3c rule (added 15 Nov 2026)

Analysis only, never counts. Script: `scripts/stage2a_calib_luck_2026_11_15.py`. Output: `runs/stage2a_calib/luck_fail.json` in the pinned copy.

**The question:** suppose the starts truly end in the same state. How often would the rule fail by chance?

**How it was computed:**
- A null model was fitted to the 14 Nov twins at the 5 burst stops. Each run's θ_i/G is the twins' shared mean, plus a lasting per-point offset for that run, plus stop-to-stop wobble. Both the offset and the wobble scale with the point's own wobble.
- One shared number was set so that the model's mean twin-pair count equals the observed 109. The model gives a twin-pair count of 109 ± 10 (5–95%: 93–126); observed 105, 110, 112.
- Under the null, all 5 runs on a layout are interchangeable: the 3 at G 1.45, plus G 1.00 and G 2.00.
- 4,000 simulated follow-ups, each with 3 layouts and 9 start pairs.
- Layouts combine as 2a §6: a layout fails if any of its pairs fails; FAIL if all 3 layouts fail.

| Rule (a start pair fails if its count is above…) | One pair | One layout | ≥ 1 of 9 pairs (no PASS) | Verdict FAIL |
|---|---|---|---|---|
| **The largest of the layout's 3 twin pairs (option 1 as proposed)** | **25.5%** | **49%** | **87%** | **11.7%** |
| 1.10 × that largest | 6.3% | 15% | 39% | 0.45% |
| 1.20 × | 0.9% | 2.4% | 7.0% | 0 |
| **1.25 ×** | **0.3%** | **0.9%** | **2.8%** | **0** |
| 1.30 × | 0.1% | 0.3% | 0.9% | 0 |
| The largest of all 9 twin pairs, pooled over the 3 layouts | 9.6% | 23% | 48% | 4.0% |
| 1.15 × the pooled largest | 0.3% | 0.8% | 2.3% | 0 |
| The largest of 10 twin pairs (4 extra twins per layout) | 9.7% | 23% | 55% | 1.5% |
| 1.15 × that largest | 0.3% | 1.0% | 2.9% | 0 |

A "0" means none in 4,000 simulated follow-ups, so under 0.03%.

**Option 1 as first proposed is far above 5%.** This doesn't depend on the model. If two starts end the same, a start pair is just one more twin pair, so it has about a 1 in 4 chance of being the largest of four. Every layout has 3 start pairs, so most layouts would fail by luck.

**Fixes** (hours include the ×1.5 margin; the base plan is 39 h):

1. **A declared margin: pass if the count ≤ 1.25 × the layout's largest twin-pair count. Recommended.**
   - Luck: 2.8% no-PASS; FAIL practically never.
   - No extra runs, **+0 h**.
   - The cost is sensitivity. Against the 2a numbers (twins about 110, so a limit of about 140), the close pairs (126–146) would mostly pass, and the far pair (359–392) would still fail clearly. That comparison is a reading only.
2. **Pool the twins across the 3 layouts, with margin 1.15.**
   - Luck: 2.3%. **+0 h.**
   - Slightly more sensitive than fix 1.
   - It assumes the twins behave alike on every layout, which isn't shown: today's twins come from one layout.
3. **More twins: 4 extra per layout instead of 2 (10 twin pairs), with margin 1.15.**
   - Luck: 2.9%.
   - It keeps each layout's own reference and is more sensitive than fix 1.
   - 9 more runs, **+23 h (about 62 h in all)**.

**Limits of this estimate:**
- It is a model fitted to one layout, one start, and 3 runs at 3.5 τ_θ. The follow-up runs 5 τ_θ.
- The rates with a margin depend on how much the twin counts spread. A wider spread than the fitted ±10 would raise them.
- The 1-in-4 result for the rule without a margin holds whatever the model.
