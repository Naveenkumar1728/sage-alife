# Stage 2a — the lock choices and the main-run plan options (7 Nov 2026)

Asked for in `STAGE2_SPEC.md` §20. **Nothing is locked, and nothing here is decided.** Every estimate includes a **×1.5 safety margin** (§5).

## In plain words

- **The shortest honest plan is about 4 nights** (up to 5 if the hold rate turns out borderline). It combines three things:
  - the Stage 2a verdict rests on **2,000 and 5,000 points**;
  - the hold rule's tails are taken **in declared batches**, stopping once the verdict is clear;
  - **10,000 points is a declared follow-up during Stage 3** (about 6–7 more nights, whenever the laptop is free).
- **A 4th worker** could bring it to about 3 nights, if a short test shows it scales. That is the author's choice.
- **Not recommended:**
  - **Free cloud.** Kaggle was already dropped over its terms (OQ-53). Colab's free tier says it prioritises interactive use and may end runtimes without warning. And "every result must match an exact replay" means re-running each result on the laptop, which saves nothing.
  - **Counting on a code speed-up.** The kernel was tuned in Stage 1. A further gain is likely small (roughly 10–30%, unmeasured). It can be tried, but the plan should not depend on it.
- **The 10,000-point speed is measured:** 1.77 × the 5,000-point speed under the same full load, which is cheaper than I had assumed.
- The full plan, all three sizes with every tail, is about **12 nights** including the margin.

## 1. The OQ-110 choices, one line each (recommended answer, and why)

B2 on the whitelist is decided (§20). The rest, for a quick check:

1. **A6's numbers:** τ_θ 10,000, τ_rate 25, floor 0.25, ceiling 4, target 0.45. Every dev run and the 98% proof used them.
2. **B2's numbers:** use 0.5, recovery over 3 rest periods. Every A6 + B2 dev run used them.
3. **OQ-79 (the swing with A6 alone):** close it as superseded. With B2 there was no swing and no two stable states in 25 frozen tests.
4. **T_return:** τ_rate (210 / 285 / 366 bins), followed for 1.5 × that. The return must come from the network itself, before A6's own rate estimate can react.
5. **Swing (P3a):** every settled-half 1,000-bin mean within ±25% of their mean. The A6-only swing fails this by far; the B2 runs pass with a CV of 1.5–4.6%.
6. **Starts:** one G (2.0). Three would triple the cost.
7. **Settling:** 1.5 τ_θ. The runs settled within about 0.3 τ_θ at 2,000 points and by about 25,000 bins at 5,000.
8. **A6-off comparison:** reported side by side, not pass/fail, reusing the Phase C runs. It is context; Stage 1 already has its verdict.
9. **P4's bound:** fewer than 1% of points ever held at the floor or ceiling. It reuses the 1% of the quiet rule, and no point has reached either bound in dev.
10. **Where the hold tails come from:** one tail per stop in each batch, at up to 50 stops in the settled half. Spreading the tails keeps the snapshot effect small (ICC 0.037).
11. **Bursts and frozen tests:** 100 bursts per size and frozen tests at 2 stops (the draft's trim). 100 bursts still detect a lingering response above about 6 firings per bin.

If §2's ideas 1 and 4 are chosen, two more lines join the lock:

12. **The batched hold test:** as in §2, idea 1.
13. **The 10,000-point follow-up rule:** as in §2, idea 4.

## 2. The ideas

| Idea | Cost / saving (with margin) | What it changes about a PASS | Risks |
|---|---|---|---|
| **1. Batched hold test** (declared before the lock) | Hold tails at 2,000 + 5,000: expected about 48 per condition at 2,000 points and 82 at 5,000, instead of 129. Saves about 30 worker-hours; worst case 150 tails (+16%). About 1 hour of my work | **Nothing in meaning:** the same "98% good, 90% clearly not" test, with both luck rates no worse than the fixed test (below) | More stops are needed per run (up to 50; they are free). The luck rates assume tails are independent; stops close in time may be a little alike, a risk the fixed test shares |
| **2. Faster code**, proven bit-identical | About 1–2 days of my work; a gain of perhaps 10–30% (unmeasured). The kernel is already tuned (Stage 1 §13 D2), and every step must touch every line. One easy fusion is visible: the write and head-advance passes | **None,** if bit-identical. Hundreds of saved tails (exact firing counts) and the snapshot-replay test are the check | Small, uncertain gain; it takes my time before the lock work. A subtle change could pass the tests yet differ somewhere, so every counted result is replayed against a saved dev run first |
| **3. Free cloud** (Kaggle / Colab) | **Kaggle: dropped 3 Oct 2026** (OQ-53, its terms limit use to ML data science). **Colab free tier** (FAQ read 7 Nov): prioritises interactive use, "Runtimes will time out if you are idle", at most 12 hours, limits "not guaranteed" and may fluctuate, free runtimes may be ended without warning, and its restricted list includes "running distributed computing workers". CPU not stated (typically 2 virtual cores) | None in meaning, if every result matches | **The exact-replay check removes the saving:** re-running a result on the laptop costs as much as running it there. Numba compiles for each CPU, so cloud and laptop may differ in the last bit. It needs the author's Google sign-in. No personal data may leave: the git history carries the author email, so only a history-free export (`git archive`) could go |
| **4. 10,000 points as a declared follow-up** in Stage 3 | Removes about 145 worker-hours from 2a. The follow-up costs about 6–7 nights (batched) whenever the laptop is free | **The 2a PASS would mean "at 2,000 and 5,000 points"** (a 2.5× range), not 10,000. The follow-up uses the same locked rules, and its result is reported beside the 2a verdict | Stage 3 would be built on a substrate shown only up to 5,000 points. The follow-up competes with Stage 3 dev runs for the laptop |
| **5. A 4th worker** (mine; the laptop has 4 physical cores) | Free; about 1.33× if it scales. Needs a test under 20 minutes | None | The laptop is fully busy (nights only). The runs may be limited by memory speed, so it may not scale: three 5,000-point jobs together ran slower per bin than one alongside 2,000-point jobs |
| **6. Mixing sizes on the workers** (mine) | Free scheduler change, so 5,000-point jobs run beside 2,000-point ones rather than three together. Gain unmeasured, plausibly 10–30% on the 5,000-point work | None (every job is independent) | Unmeasured |
| **7. Running day and night on free days** (mine) | Fewer calendar days; the same hours | None | The author's laptop time |

**Idea 1's design** (exact binomial calculation):
- **Looks:** after 43, 86 and 150 tails, each batch taking one tail per stop.
- **Pass early** if 0 tails are out after 43, or at most 2 after 86.
- **Final rule:** pass if at most 8 of 150 are out.
- **Fail** as soon as 9 are out.
- Compared with the fixed test (129 tails, at most 7 out):

  | | Luck-pass for a 90% Sage | Luck-fail for a 98% Sage, per condition |
  |---|---|---|
  | batched | 4.1% | 0.32% |
  | fixed | 4.8% | 0.46% |

- **Expected tails:** 48 if 0.3% of tails go out (what 2,000 points shows), 82 if 2% go out, 129 if 5% go out.

**Can they be combined safely?**
- **Yes:** 1 + 4 + 5 + 6 + 7 all are. Each changes only how many tails are taken (declared before the lock), which sizes the verdict covers (declared), or how the jobs are scheduled.
- **Idea 2** combines safely only if it is proven bit-identical before the main run starts. Otherwise it is left out, not waited for.
- **Idea 3** is left out (above).

## 3. The shortest honest plan

| Plan (3 layouts, one start) | Worker-hours, with margin | On 3 workers | Nights of 10 h |
|---|---|---|---|
| All three sizes, fixed hold test (the draft) | 359 | 120 h | **about 12** |
| 2,000 + 5,000, fixed | 142 | 47 h | about 5 |
| **2,000 + 5,000, batched (recommended)** | **113 expected, 153 at worst** | **38–51 h** | **about 4 (up to 5)** |
| the same with a 4th worker, if it scales | same | 28–38 h | about 3–4 |
| 10,000 follow-up later (batched) | about 185 | 62 h | about 6 |

The order (recommended):
1. The author approves the §1 lines and picks the plan.
2. I write the lock commit, then build the main-run script with tests and a short dev trial on seed 0 that never counts. About 1 day of my work, plus about 2 hours of computer time.
3. The [another project] pause.
4. The main run: 2,000 points first, then 5,000.
   - A declared skip: if the verdict is already FAIL after 2,000 points, 5,000 is skipped, because it cannot change a FAIL.
5. The 10,000-point follow-up during Stage 3.

## 4. The 10,000-point speed (measured 7 Nov, laptop free)

`scripts/stage2a_speed_2026_11_07.py`, raw numbers in `reports/stage2a_speed_2026-11-07.json`:
- B2 + A6 at target 0.45, 3 runs at once (seeds 0–2), 1,000 timed bins after 300 warm-up bins.
- **10,000 points took 405 ms per bin; 5,000 points took 229 ms. The ratio is 1.77** (I had assumed 2.2).
- Today's absolute speeds are slower than the settled 6 Nov runs (5,000-point tails then: 145 ms per bin).
  - The cause is not known: it may be the laptop's power mode at night, or the different start.
  - Also, for about 2 of the 5 minutes of the 5,000-point test, a small calculation of mine was running beside it. My mistake; the 10,000-point test ran clean.
  - The costs above therefore use the ratio on the settled 5,000-point speed (10,000 points at about 257 ms per bin), with the ×1.5 margin.
- Building a 10,000-point layout takes about 7 seconds.

## 5. The safety margin

Every estimate above is multiplied by 1.5:
- The proof run took 5.8 hours against my 2.5–3. I had left out the driven bins before each tail; that part is now in the cost.
- Today's speeds ran about 1.6× slower than those measured on 6 Nov, for a reason not yet known.
- 1.5 covers the second.
