# Stage 2a P3c follow-up — run report (17 Nov 2026)

> **Designed after the 2a FAIL; 2a stays FAIL.** This is reported beside Stage 2a, never instead of it.
> Rule book: `STAGE2A_FOLLOWUP_RULEBOOK.md`, LOCKED by the author 16 Nov 2026, lock commit `33a5d4e`.

## In plain words

- **Official verdict: FAIL.** P3c fails on all 3 layouts (20, 21, 22).
- On every layout, the pair of starts furthest apart (G 1.00 against G 2.00) differs from it by more than the twins allow. On layout 22, G 1.45 against G 2.00 fails as well.
- 6 of the 9 start pairs pass.
- **Stage 2a stays FAIL.** No rule or verdict changed.
- Like Stage 1 and 2a, nothing here says anything about meaning, cognition or consciousness.

## 1. How the run went

- **Runs:** 15, from the pinned copy `~/sage-followup` at commit `33a5d4e`. There was one session (16 Nov 16:57 to 17 Nov 09:25, 16.5 h), with no interruptions and a clean tree.
- **Length and stops:** every run lasted the full 5 τ_θ (419,876 bins). Each had its settled half from bin 209,938, 43 hold stops, and the poke seed stated in the rule book.
- **Speed:** each run took 3.1–3.5 h, three at a time, faster than the 14 Nov calibration (3.6 h for 3.5 τ_θ). The estimate was about 26 h, or 39 h with the margin.
- **Output:** `runs/stage2a_followup/` in the pinned copy, with `VERDICT.md`, `verdict.json` and `manifest.json`. The folder is git-ignored.

## 2. The verdict

**The rule (rule book §8–§10):**
- Each pair's count is the number of points that P3c flags, using the 2a per-point formula at hold stops 9, 17, 26, 34 and 43.
- A start pair passes if its count is at most 1.25 × the largest of the layout's 3 twin-pair counts. The twin pairs are the 3 pairs among the runs at G 1.45: the start run plus twins 2 and 3.
- A layout fails if any of its start pairs fails. FAIL if all 3 layouts fail.

| Layout | Twin-pair counts | Limit (1.25 × largest) | 1.00 vs 1.45 | 1.00 vs 2.00 | 1.45 vs 2.00 | Layout |
|---|---|---|---|---|---|---|
| 20 | 150, 144, 127 | 187.5 | 167 pass | **255 FAIL** | 179 pass | **FAIL** |
| 21 | 153, 144, 148 | 191.25 | 159 pass | **252 FAIL** | 176 pass | **FAIL** |
| 22 | 141, 143, 139 | 178.75 | 176 pass | **266 FAIL** | **193 FAIL** | **FAIL** |

**FAIL: P3c fails on every layout.**

**The luck rate, re-estimated from this run's own twins (reported only; the verdict is unchanged):**
- The 15 Nov model, refitted to each layout's 3 twins, gives a chance of failing by luck of 0.15%, 0.35% and 0.35% per layout.
- It gives **0.8%** for "at least 1 of the 9 start pairs fails by chance". The one-layout model of 15 Nov gave 2.8%.
- So bad luck is very unlikely to explain the FAIL under the null. This rests on the same kind of model, now fitted to 3 layouts at 5 τ_θ.

**Twins flag more at 5 τ_θ than at 3.5 τ_θ:** 127–153 here, against 105–112 in the calibration. That is expected. P3c's allowance shrinks as runs settle (calibration report §2), which is why the rule compares start pairs with twins measured at the same stops.

## 3. Readings (exploratory, never pass/fail)

All of these were looked at after the verdict. They change nothing.

**1. The twin floor is unchanged.** The point-by-point gap between twins (mean |Δ log θ/G|) is 0.35–0.39%, flat from the first hold stop to the last, on all 3 layouts. That is the same 0.37% as in the 14 Nov calibration, so chaos sets the same floor here.

**2. G 1.00 is still converging.**

| Pair | Gap, first → last hold stop | Fitted floor (floor + exp) | Decay time |
|---|---|---|---|
| 1.00 vs 2.00 | 1.86–1.91% → 0.60–0.65% | 0.49–0.55% | 0.93–1.03 τ_θ |
| 1.00 vs 1.45 | 1.19–1.24% → 0.46–0.50% | 0.40–0.50% | 0.74–0.97 τ_θ |
| 1.45 vs 2.00 | 0.80% → 0.40–0.44% | 0.37–0.41% | 0.79–1.25 τ_θ |
| Twins | 0.36–0.39% → 0.35–0.38% | flat (about 0.37%) | — |

- Threshold drift at the end is 0.34–0.40% per τ_θ at G 1.00. That is about 2–4 times the G 1.45 start run (0.11–0.18%; its twins 0.16–0.22%) and 3.5–5 times G 2.00 (0.08–0.10%). All are far inside the 5% P1a limit.
  - *Correction:* the 17 Nov chat summary said "2–4 times that of the other starts". Against G 2.00 it is 3.5–5 times.
- Over closer-spaced stops, the P3c count for 1.00 vs 2.00 still falls towards the end (for example 1,264 → 1,078 on layout 20), while every other pair's count rises. Those pairs behave like the twins, whose allowance shrinks as they settle.
- G 1.45 vs 2.00 ends at about the twin floor. The pairs that include G 1.00 do not yet.

**3. A small lasting memory of the start is not ruled out.**
- The fitted floors for the pairs that include G 1.00 sit above the twin floor (about 0.5% against 0.37%).
- This data can't tell a real floor from a slower decay that the fit reads as a floor.
- The one-sided offset (the signed gap of the lower start minus the higher start, over the 5 stops) is tiny: +0.06%, +0.17% and +0.10% for 1.00 vs 2.00. On layouts 21 and 22 it lies just outside the twins' range (−0.11% to +0.06%, and −0.02% to +0.04%).
- Points flagged in all 3 start pairs: 9, 14 and 23 of 2,000.

**4. The network-wide averages are identical across starts.** On each layout:
- the mean θ/G at the end agrees to within 0.0005 across all 5 runs (0.3463–0.3467, 0.3440–0.3445 and 0.3451–0.3456);
- m_direct is 0.9837–0.9838 in every run.

What differs is the point-by-point pattern, and only for the starts furthest apart.

**So:** "G 1.00 hadn't finished settling" fits the shrinking gap and the higher drift. A small lasting memory of the start fits the floors and the slight offset. **Neither is shown.**

## 4. What this changes

- **Nothing in Stage 2a's verdict: it stays FAIL.**
- The follow-up's own verdict is FAIL.
- **Stage 2a is closed (the author, 18 Nov):** no further 2a tests. See `HANDOFF.md` and `STAGE2_SPEC.md`.
- **Note for Stage 3:** gentle starts settle slowly. Here G 1.00 still drifted about 2–4 times as fast as the G 1.45 start (3.5–5 times G 2.00) after 5 τ_θ, and its gap to the others was still closing. A Stage 3 life that begins from a gentle state may need longer to settle before anything is measured.
