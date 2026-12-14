# Stage 2a rule book — review of "luck-fail" (4 Nov 2026)

**DEV ONLY. The rule book stays DRAFT, not locked.** This review answers the design session's question of 4 Nov 2026 (`STAGE2_SPEC.md` §13). It changes no rule. It uses the existing dev data only (seed 0), with no new runs. The calculations are in this report; the inputs are the tail files of the 30 Oct and 2 Nov nights and `reports/stage2a_2026-11-02_summary.json`.

## Plain-words summary

- **The design session's sums are right, but the draft has more conditions than five.**
  - If a single tail holds with probability 0.96, then P(at least 24 of 25 hold) = 0.736.
  - The draft asks this of every layout at every size: 3 × 3 = **9 conditions** for one start, 27 for three starts. That gives P(all pass) = 0.063 (one start), or about 0.0003 (three starts).
- **Most of those luck-fails would come out INCONCLUSIVE, not FAIL.** The draft's verdict is FAIL only if a condition fails on *every* layout at some size. A luck-fail on one layout makes the layouts disagree, which is INCONCLUSIVE. By luck alone, about 5% of runs would be FAIL and about 88% INCONCLUSIVE.
- **The hold rate is known only roughly.** 24 of 25 tails held at each size; pooled, 48 of 50, which gives a 95% range of 0.86 to 0.995. The two sizes show no difference, but 25 tails could not show one. 10,000 points and seeds 1–3 have not been measured.
  - It may well differ by layout: across A6 targets 0.25 / 0.30 / 0.35 / 0.40 it went 0 / 3 / 18 / 24 of 25, so it is very sensitive to the settled state.
- **The conditions are independent; the tails within one are not quite.** Different layouts and sizes are separate runs, so they are independent. The 5 tails at one stop share that stop's slowly changing thresholds, so they are not fully independent. One failure per size is too few to measure how much that matters.
- **"Never goes out" cannot be tested as "all 25 hold".**
  - In a finite network without pokes, silence is permanent once reached: the failed tails went to exactly 0 firings and stayed there. So every hum goes out eventually, and "holds" can only mean "rarely goes out", that is, a long expected lifetime.
  - Even a Sage whose tails hold 99% of the time passes "all 25 of 25" in only 78% of conditions, and all 9 conditions together only 10% of the time.
- **Option 1 (at least 21 of 25) fixes luck-fail but cannot tell a good Sage from a weak one.**
  - Luck-fail is 0.3% per condition, 2.5% over 9.
  - But a Sage whose tails hold only 80% of the time would still pass a condition 42% of the time, and one at 90% would pass 90% of the time. 25 tails are too few to separate 0.96 from 0.85.
  - Also, 21 was picked from the observed 0.96, so it is tuned to results already seen.
- **Option 2 (improve Sage until about 25 of 25, then lock) also needs a rule that can be tested.** A dev result of 25 of 25 shows only that the rate is above about 0.89 (95% bound). Whatever the rate turns out to be, the lock needs a declared rate and enough tails.
- **What I would change: declare what "holds" means as a rate, and run enough tails to test it.**
  - Two numbers say what "holds" means: the rate a Sage that holds should pass at, and the rate that clearly does not hold. Then choose the number of tails and the pass mark so that a Sage that holds passes all 9 conditions about 96% of the time, and a Sage that does not passes a condition at most 5% of the time.
  - Tails are cheap next to the rest of the run, about 0.7 worker-hours per extra tail per condition across all layouts and sizes. Suggestions are in §3.
- **The other rules have the same problem, or its opposite:**
  - **the return-time guard** (OQ-98): about a 16% chance that some curve fails by luck (§4.1);
  - **"settles"**: a tolerance built from noise alone would *fail* the 2,000-point run over a 1.5% shortfall that means nothing, because the rate estimate is so precise (§4.2);
  - **evenness**: the CV test sits exactly at chance (§4.3);
  - **the two-stable-states test**: it is an "all of n" rule like the tails (§4.4);
  - **"same state from every start"**: it is a per-point test that will flag about 5% of points by luck (§4.5).

  Not saturated, swing and the bounds have large margins and no luck problem.

## 1. The maths, checked

Assuming independent tails, each holding with probability p:

| rule (per condition, 25 tails) | pass at p = 0.96 | all 9 pass | pass at p = 0.90 | pass at p = 0.85 | pass at p = 0.80 |
|---|---|---|---|---|---|
| all 25 | 0.360 | 0.0001 | 0.072 | 0.017 | 0.004 |
| ≥ 24 (draft) | **0.736** | **0.063** | 0.271 | 0.093 | 0.027 |
| ≥ 23 | 0.924 | 0.489 | 0.537 | 0.254 | 0.098 |
| ≥ 22 | 0.984 | 0.861 | 0.764 | 0.471 | 0.234 |
| ≥ 21 (design session option 1) | 0.997 | 0.975 | 0.902 | 0.682 | 0.421 |

- **The design session's figures:** 0.736 per condition, and 0.736⁵ = 0.216 for five conditions. Both correct.
- **The draft's count:** 9 conditions for one start (0.063), 27 for three (0.0003).
- **Option 1's figures:** 0.3% luck-fail per condition, and 1.4% over five, both correct (2.5% over 9).
- **For "all n hold" to pass 9 conditions 90% of the time,** each tail must hold with p ≥ 0.9995.
- **How a luck-fail lands under the draft's verdict:**
  - P(FAIL by luck at one size) = P(all 3 layouts fail) = 0.264³ = 0.018, or about 5% over 3 sizes;
  - P(INCONCLUSIVE) is about 88%;
  - P(PASS) is 6%.

**Independence:**
- **Across layouts and sizes,** the runs are separate, so the conditions are independent.
- **Across starts on one layout,** the runs are separate, but they share the layout, so a weak layout weakens all of them.
- **Within a condition:**
  - Tails at one stop start 100 bins apart. Chaos makes their fast state unrelated within about 50 bins, but they share the stop's thresholds, which change over τ_θ (84,000 bins at 2,000 points).
  - So the 25 tails behave like somewhere between 5 and 25 independent tries. With one failure per size, this cannot be measured.
  - The fix is cheap: start tails from many stops, a few per stop.

## 2. What the data say about the hold rate

| | 2,000 points | 5,000 points | pooled |
|---|---|---|---|
| tails that hold | 24 of 25 | 24 of 25 | 48 of 50 |
| 95% range for the per-tail hold rate | 0.80 to 0.999 | 0.80 to 0.999 | 0.86 to 0.995 |
| the failed tail | stop 4, +400: held, then went out at bin 1,393 | stop 4, +100: held, then went out at bin 815 | |
| mean lifetime, from total tail time | about 49,000 bins | about 49,000 bins | about 49,000 bins (95% range 14,000 to 405,000) |

- **Both failures look like a sudden collapse after a long hold.** Activity was normal (about 177 per bin at 5,000) and then went to exactly 0. That is what a rare random event would look like, so a rate per unit time (a lifetime) describes "holds" better than a count of tails.
- **A6's target matters a lot:**

  | target | 0.25 | 0.30 | 0.35 | 0.40 |
  |---|---|---|---|---|
  | tails that hold (of 25) | 0 | 3 | 18 | 24 |

  So the hold rate may well differ between layouts and sizes, and only seeds 1–3 and 10,000 points can show it.

## 3. Suggestions for the hold rule (P1b)

**A lifetime and a per-tail rate are the same thing.** A tail lasts 2,000 bins (Stage 1, U3). A per-tail hold rate p is the same as a mean lifetime of −2,000 / ln p bins:
- p = 0.95 means about 39,000 bins;
- p = 0.98 means about 99,000 bins;
- p = 0.99 means about 199,000 bins.

For scale, A6's slow clock τ_θ is 84,000 / 114,000 / 147,000 bins at 2,000 / 5,000 / 10,000 points, which corresponds to p = 0.976 / 0.983 / 0.986.

**The fixed-size designs.** Each design gives about a 4% chance that a Sage meeting the "good" rate fails somewhere among the 9 conditions by luck, and at most a 5% chance that a Sage at the "bad" rate passes a condition:

| meaning: "good" / "clearly not" | tails per condition | pass if at most … go out | extra cost over 25 tails (one start) |
|---|---|---|---|
| 0.95 / 0.80 ("rarely goes out") | 76 | 9 | +36 worker-h, about 1.5 nights |
| 0.98 / 0.90 (the hum outlives τ_θ) | 129 | 7 | +73 worker-h, about 3 nights |
| 0.99 / 0.95 ("almost never") | 260 | 7 | +164 worker-h, about 7 nights |

In each design the "clearly not" rate means a lifetime about 5× shorter than the "good" one.

**Cost basis:** one 2,000-bin tail takes about 90 s at 2,000 points and 232 s at 5,000 (measured under load, 2 Nov), and about 515 s at 10,000 (scaled). Across 3 sizes and 3 layouts that is about 0.7 worker-hours per tail per condition, and about 17 worker-hours for the draft's 25. The draft's cost table said 11; corrected. For three starts, multiply by 3.

**For information only, not a reason to choose:** if the true rate is the 0.96 seen so far, a Sage would pass all 9 conditions with probability:
- 0.99 under the first design;
- 0.24 under the second;
- about 0 under the third.

**Suggestions** (recommended first):
1. **Declare "holds" as: the unpoked hum outlives A6's own slow clock τ_θ on average.** "Good" is 0.98 per tail and "clearly not" is 0.90. That means 129 tails per condition, pass if at most 7 go out, started from about 40 stops, 3 per stop.
   - *Reason:* the number comes from Sage's own longest clock, not from the results. "Never goes out on its own" becomes "lasts longer than anything Sage adapts over".
   - *Cost:* about 90 worker-hours for tails, one start (+73 over the draft, about 3 nights).
   - The measured lifetime (about 0.6 τ_θ) sits between the two rates. So this probably means option 2 in practice: improve Sage in dev first, then lock.
2. **The same meaning, tested in steps.** Run tails in batches and stop as soon as the evidence is decided (a sequential test, declared in advance, capped at 300 tails).
   - *Reason:* about 45–60 tails on average for a Sage that clearly holds, about half the cost.
   - *But:* a Sage near the line needs about 105 on average and up to 300, so night plans are harder to predict.
3. **A looser meaning: "rarely goes out",** 0.95 / 0.80. 76 tails, pass if at most 9 go out.
   - *Reason:* the cheapest honest version (+36 worker-hours).
   - *But:* it claims less than the author's vision. It is a lifetime of only about 20 tail windows.

**Not recommended:**
- **Pooling the 3 layouts at each size.** It gives 3× the tails per test at no extra cost, but it hides a single weak layout, and the verdict is meant to be per layout.
- **"Improve until 25 of 25, then lock" with the rule unchanged.** It still fails by luck 22% of the time per condition even at p = 0.99.

## 4. The other draft rules

### 4.1 Return time (P2, the guard approved as OQ-98 option 1)

I measured the guard with no burst at all: 200 pairs of unrelated moments of the saved 2,000-point background, split into halves, 4,000 times.

- **Per window, the chance of a replicated excursion is 0.0012** (theory for independent halves: 2 × 0.025² = 0.00125).
- **After T_return there are about 11 windows** (T_return = τ_rate = 210 bins, follow-up 315 bins). So **each response curve has a 1.0% chance** of a chance excursion that pushes its return time past T_return, which is a fail.
- **Overall:** 2 burst sizes × 9 conditions = 18 curves, so **about a 16% chance of at least one luck-fail** (42% with three starts).

Suggestions:
1. **Keep the approved guard, but give each half a wider interval:** 98% for one start, 98.7% for three. That keeps the overall luck-fail at about 5%. *Recommended:* the same rule, with the level declared from the number of curves, not from the data.
2. **One test per curve after T_return:** the total extra firings from T_return to the end must lie inside its interval at 1 − 0.05/18. *Reason:* also more sensitive to a small lingering tail.
3. **Leave it** and accept about a 16% luck-fail risk, most of which would be INCONCLUSIVE.

### 4.2 Settles (P1a): the opposite problem

The draft takes the tolerance "from the noise expected of a rate estimate". But over the settled half that noise is tiny: about 0.2% of the target.
- At 2,000 points the rate is 0.985 of target, about 9 noise-widths off, so it would fail.
- At 5,000 points it is 0.999, which would pass.

A 1.5% shortfall says nothing about whether Sage settles. The same applies to "thresholds stopped drifting". So the tolerance must be a declared margin that means something, with the noise checked to be far smaller than the margin.

Suggestions:
1. **Within ±5% of the target, and thresholds drifting less than 5% per τ_θ over the settled half.** *Recommended:* this is a small change next to the factor-of-two differences between the targets tried, and 20× the estimate's noise.
2. **±10%,** matching the "within 10% of target" figure already reported per point.
3. **Keep the noise rule.** It would fail on meaningless shortfalls.

### 4.3 Evenness (P1d)

- **No silent point:** each point is expected to fire about 54–95 times in the 2,000 driven bins, so the luck-fail is negligible.
- **Region rates within 1.25×:** the observed values are 1.02–1.05, and region noise is far smaller. No problem.
- **"Per-point CV no larger than random firing would give"** puts the line exactly at chance. A Sage exactly as even as random firing would fail about half the time. Today's values (0.05–0.09 against 0.10–0.13) clear it easily, but the rule should not depend on that.

Suggestions:
1. **Compare with the 99.5% upper value of the CV under random firing,** computed for that size (about 4–5% above the expected CV at 2,000 points). *Recommended:* it keeps the meaning "no more uneven than chance" and lets a chance-level Sage pass.
2. Keep the line at the expected CV and state that it sits at chance.
3. Use a margin, for example ≤ 1.1 × the random CV.

### 4.4 No two stable states (P3b): also "all of n"

All 5 frozen tests per condition must agree, 45 over 9 conditions. Agreement was 25 of 25 so far, which only bounds the chance of a luck disagreement below about 11%.

Suggestions:
1. **Count two stable states only if the same split shows at 2 or more stops,** the same principle as the split-half guard. *Recommended.*
2. **A declared rate test, as for the tails.**
3. **Keep all-5,** and treat a single disagreement as INCONCLUSIVE, not FAIL. That is already the effect of the draft's verdict.

### 4.5 Same state from every start (P3c, only if three starts)

"Point by point, within the agreement expected from threshold noise": if that is a 95% tolerance per point, about 5% of 2,000–10,000 points will fall outside by luck. The draft does not say how many may.

Suggestions:
1. **Allow at most 5% + a declared margin of points outside,** or use one network-wide statistic (the correlation of θ_i/G between starts). *Recommended.*
2. **Test the mean |difference| against the noise level.**
3. **Drop P3c if one start is chosen.**

### 4.6 No luck problem

- **Not saturated:** 17–24% of the ceiling against a limit of 80%.
- **Swing:** the CV of 1,000-bin means is 1.5–4.6% against a ±25% limit, more than 5 standard deviations.
- **Bounds:** no point at the floor or ceiling so far.

## 5. Also found

- **OQ-97 option 3 cannot be done "from the saved runs"** as I wrote on 4 Nov. That was my error. The burst runs saved only network-wide counts per bin, not regions. The branches can be re-made exactly (they are deterministic and checked bit for bit against the saved counts). That takes about 30 worker-minutes after a small code change. Raised as OQ-99.
- **Cost table correction:** 25 tails at 5,000 points take about 1.6 h (measured), not 1.0 h; at 10,000, about 3.5 h.
