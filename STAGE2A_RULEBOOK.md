# Stage 2a rule book — LOCKED

**LOCKED 7 November 2026.** the author: "OQ-112: 3.5 τ_θ. Write the lock commit." Locked by the commit that turns `STAGE2A_RULEBOOK_DRAFT.md` into this file (`git log --follow STAGE2A_RULEBOOK.md`; the draft's history is kept there).
- **Shown to the design session before any counted run starts** (`STAGE2_SPEC.md` §21).
- Before the first counted run, a correction the design session asks for is made only as a recorded amendment (§12), with its reason. From the first counted run on, nothing here changes.
- Every number below comes from a stated principle, or from a decision recorded in `STAGE2_SPEC.md` and `OPEN_QUESTIONS.md`. **Three decisions were made after seeing dev data,** and are marked as such wherever they apply (§11).
- Nothing here changes Stage 1, its frozen `PREREGISTRATION.md` or its verdict (FAIL).

**What a PASS would show:** only that this substrate, with self-steadying (A6) and tired threads (B2), keeps a stable background and answers a poke without running away, at 2,000 and 5,000 points. Like Stage 1, it would show nothing about meaning, cognition or consciousness.

## 1. The question

With B2 and A6, does Sage settle into a state where:
1. a low background keeps going on its own once lit (how evenly it is spread is reported, not judged; only an anti-cheat guard applies, P1d);
2. a poke's extra activity spreads and returns to that background within a declared time, with no runaway;
3. there is no swing and no two stable states, and every start reaches the same state;

at both sizes and on every layout? Pokes are events, not life support. Chaos (a poke changing which points fire, for good) is measured and reported, not judged.

## 2. Physics: the whitelist at the lock

- **A1–A5:** exactly Stage 1 (`CLAUDE.md` §1a; A3 with per-point θ_i drawn uniform in [0.5, 1.5] × θ from the geometry stream).
- **A6 — self-steadying** (form `STAGE2_SPEC.md` §2.1; numbers OQ-78, approved 7 Nov 2026):

  | | |
  |---|---|
  | target r* | **0.45** firings per point per time unit, at every size (OQ-95, OQ-96, OQ-108) |
  | τ_θ (threshold timescale) | **10,000** time units |
  | τ_rate (rate averaging window) | **25** time units |
  | floor / ceiling | **0.25 × θ / 4 × θ** |

  A6 runs at one speed throughout, the undriven tails included, with no special mode. Thresholds start at the layout's θ_i.
- **B2 — tired threads** (form `STAGE2_SPEC.md` §7.2; numbers OQ-91, approved 7 Nov 2026): **use 0.5, recovery over 3 rest periods.**
- **B1 (calming points) is off and is not on the whitelist.**
- **Built-in evenness, kept for 2a** (the author, 5 Nov; revisited in Stage 3): every point has the same target, and points are scattered uniformly.
- **The code enforces the lock:** a reportable run with A6 or B2 on must use exactly these numbers, and B1 is refused in any run that is not a dev run (`sage/runner.py`, `sage/stage2a_lock.py`).

## 3. Fixed per-size constants

Reused from Stage 1's reference geometries (calibration seed 999); never re-derived.

| | 2,000 points | 5,000 points | 10,000 points (follow-up, §9) |
|---|---|---|---|
| dt | 0.0042530 | 0.0030260 | 0.0024393 |
| steps per bin | 28 | 29 | 28 |
| n_ref (rest period, steps) | 141 | 144 | 141 |
| bin (time units) | 0.11908291 | 0.08775461 | 0.06829934 |
| τ_θ in bins | 83,975.1 | 113,954.1 | 146,414.3 |
| T_fade (Stage 1 passive fade) | 40 bins | 53 | 68 |
| firing ceiling (steps per bin ÷ (n_ref + 1)) | 0.1986 | 0.2014 | 0.1986 |

Pokes: 20 per time unit at random input points (A5). Network-quiet (the Stage 1 tail rule): a 10-bin stretch in which at most 1% of the points fire.

## 4. The runs

| | Locked |
|---|---|
| **Layouts** | seeds **1, 2, 3**, never replaced; poke seed = layout seed + 1,000,003 |
| **Sizes counted in the verdict** | **2,000 and 5,000 points.** 10,000 points is a declared follow-up (§9) |
| **Starts** (OQ-110 choice 6) | **2,000 points: G = 1.00, 1.45 and 2.00. 5,000 points: G = 2.00.** Only θ_i/G matters, so these are different starting threshold levels |
| **Run length** | **2,000 points: 3.5 τ_θ = 293,913 bins** (OQ-111, OQ-112; *decided after the start check*, §11). **5,000 points: 2 τ_θ = 227,908 bins** (OQ-110 choice 7). Pokes on, A6 and B2 on, from the layout's starting state |
| **Settled half** | the second half of the run: bins [total ÷ 2, total) |
| **Hold stops** | 43, evenly spaced in the settled half: stop k at half + round(k × (total − half) / 43), k = 1…43, the last at the run's end. A snapshot is saved at each |
| **Burst stops** | hold stops **9, 17, 26, 34 and 43** (round(k × 43 / 5), k = 1…5) |
| **Frozen-test stops** | burst stops **1 and 5** (hold stops 9 and 43) |

One "condition" is one layout at one size with one start: 9 conditions at 2,000 points and 3 at 5,000.

### 4.1 Hold tails (for P1b)

Each tail continues from a hold-stop snapshot with pokes on for an offset (0, 100, 200 or 300 bins), then runs **2,000 bins with pokes off, A6 and B2 on.** It **holds** if no network-quiet stretch begins anywhere in it (the Stage 1 tail class "holds"). Otherwise it **goes out**.

The tails come in three batches (OQ-110 choice 10, the batched test of 7 Nov):

| Batch | Tails | Offsets |
|---|---|---|
| 1 | 43 | +0 at every stop |
| 2 | 43 | +100 at every stop |
| 3 | 64 | +200 at every stop, and +300 at the 21 even-numbered stops (2, 4, …, 42) |

Every tail saves its firings (point, bin) and each point's firings in the driven bins before it (OQ-104).

### 4.2 Bursts (for P2)

- **At each burst stop:** a control run continues from the snapshot, with pokes, A6 and B2 on. 20 burst moments, 100 bins apart, at 0, 100, …, 1,900 bins after the stop.
- **At each moment, two twins** are copied from the control's exact state: a burst of **1** extra poke and a burst of **5** extra pokes, given at the twin's first step.
- **Where the extra pokes go:** at input points drawn uniformly from their own generator, never from a Sage random stream. The generator's seed is (20261107, layout seed, size, round(100 × G), burst stop, moment). The sizes are nested: the 1-poke burst is the first point of the 5-poke burst.
- **How long each twin runs:** the follow-up L = 1.5 × T_return bins (315 at 2,000 points, 428 at 5,000), compared bin by bin with the control.
- **Checks:** every twin's random streams equal the control's at its end. A twin with no burst equals the control bitwise. If either check fails, the run stops with an error.
- **100 bursts per burst size per condition** (5 stops × 20 moments; OQ-110 choice 11).

### 4.3 Frozen tests (for P3b)

- **When:** at each frozen-test stop, the thresholds are frozen at the stop's values, the pokes are on, and the network runs **5,000 bins** from two starts.
- **The silent start:** the stop's state with no waves and no rest counters.
- **The rhythm start:** the wave state of a network-wide rhythm on the same layout, taken from plain Stage 1 at G = 3.0 after 300 driven bins from silence, with its waves scaled by G / 3.0.
- In both starts, B2's resources begin at rest (all 1).
- **End state** (as in every dev frozen test since 28 Oct): "active" if the 12-bin running mean of firings is at least 2% of the points in more than half of the last 500 bins; otherwise "silent".

## 5. Pass conditions

Each must hold for every condition (layout, size, start) unless stated.

**P1 — Background.**
- **(a) Settles** (OQ-101; run length §4): over the settled half,
  - the network firing rate is within **±5% of the target**, and
  - the network-mean threshold drifts **less than 5% per τ_θ**: |ln(mean θ at the last record ÷ mean θ at the first record in the settled half)| ÷ (their distance in τ_θ). Mean θ is recorded every 1,000 bins and at every stop.
- **(b) Holds** (OQ-100; the batched test of 7 Nov): the undriven hum outlasts τ_θ on average. A Sage holding 98% of tails is good; 90% is clearly not.
  - **Looks after 43, 86 and 150 tails** (the end of each batch, §4.1).
  - **Pass early** if 0 tails are out after 43, or at most 2 out after 86. **Pass** if at most 8 of 150 are out. **Fail** as soon as 9 are out.
  - Exact binomial luck rates: luck-pass for a 90% Sage 4.1%; luck-fail for a 98% Sage 0.32% per condition (about 3.8% over all 12 conditions).
  - The rule is proven reachable: 738 of 740 dev tails held (`reports/STAGE2A_PROOF98_2026-11-06.md`).
- **(c) Not saturated:** the mean firing fraction is at most 0.8 × the ceiling (Stage 1 §15 D3), over the settled half of the run and over every held tail.
- **(d) Anti-cheat guard** (OQ-103). Unevenness is reported, not judged.
  - **No region is ever silent:** none in the 500 driven bins before each hold stop, and none in every held tail's last 500 bins.
  - **At least half of all points fire** in every held tail's last 500 bins. ("Half" is the author's authored number.)

**P2 — Response** (OQ-97, OQ-98, OQ-101; T_return OQ-110 choice 4). For each burst size, per condition, using the 100 bursts:
- **The measure:** a burst's extra firings, twin minus control, summed over 10-bin windows from the burst.
- **Split the bursts into two halves** by alternate moments in time order. For each half and window, the burst-to-burst interval is mean ± t(level, 49) × SD ÷ √50, at **level 98.1%** (24 curves = 3 layouts × 4 starts × 2 burst sizes; OQ-110 re-derivation).
- **When a window is outside:** both halves' intervals exclude 0 on the same side.
- **The return time:** the start of the first window from which every later window, to the end of the follow-up, is inside.
- **Pass** if the return time is at most **T_return = τ_rate in bins: 210 at 2,000 points, 285 at 5,000.**
- **Runaway:** the last window of the follow-up is still outside. P2 fails.

**P3 — No swing, no two stable states, the same state from every start.**
- **(a) No swing** (OQ-110 choice 5): every 1,000-bin mean of the settled half (whole blocks from its start) is within **±25%** of those means' average.
- **(b) No two stable states** (OQ-101): at a frozen-test stop, the silent and rhythm starts end in different states. That counts only if it shows at **both** frozen-test stops (2 or more stops).
- **(c) Same state from every start** (2,000 points only, where there are three starts; OQ-110 re-derivation):
  - **Which stops:** for each layout and each pair of starts, each point's θ_i/G is taken at the 5 burst stops of each start.
  - **When a point is flagged:** if |mean_a − mean_b| > t(0.975, 8) × √((s_a² + s_b²) / 5), with sample SDs over the 5 stops.
  - **Pass** if at most **126 of 2,000** points are flagged: the count that random 5% flagging exceeds with probability 0.05 / 9 (9 comparisons).

**P4 — The bounds do not decide the result** (OQ-110 choice 9): fewer than **1%** of points are ever held at the floor or ceiling **during the settled half**.
- *Counting over the settled half only was decided after the start check* (§11).
- A point counts if A6 clamped its threshold to the floor or ceiling at any step of the settled half.

## 6. The verdict

**Order of reading:**
1. A condition **cannot be evaluated** if its data is missing or a check failed.
2. A pass condition **fails on a layout** at a size if it fails for any start there.
3. **FAIL:** some pass condition fails on all 3 layouts at some size.
4. **PASS:** every pass condition holds for every condition at both sizes.
5. **INCONCLUSIVE:** anything else. Layouts disagree, or a condition cannot be evaluated. The reason is stated, as in Stage 1.

**The 2,000-point leg runs first.** If the verdict is already FAIL after it, the 5,000-point leg is skipped, because it cannot change a FAIL (7 Nov plan rule).

**The verdict file states plainly:**
- the sizes it covers (2,000 and 5,000 points);
- that a PASS shows nothing about meaning, cognition or consciousness;
- the three decisions made after seeing dev data (§11).

## 7. Reported, never pass/fail

- **After a burst (chaos):** the share of points reached, the time to reach half, and the late level against two unrelated moments.
- **The firing record:** m_direct, θ/G, and rate ÷ target, through the run.
- **Background spread:** per-point CV and region spread. Every point's firings are saved.
- **The return time itself:** lingering is reported, with no lower limit (OQ-97). So are per-region responses (OQ-99).
- **The A6-off comparison** (OQ-110 choice 8): Stage 1 physics on the same layouts, side by side, taken from the Phase C runs (tails and m_direct at 2,000 and 5,000 points, seeds 1–3). No new runs.
- **Observed pacemakers,** described as in Stage 1 (§15.3 U1).

## 8. Checks before and during the counted runs

- **Exact-match checks:** before the first counted job, a saved dev tail is re-run from its snapshot and must match exactly (class, onset and firing count). Every twin's random-stream check applies throughout. Any failure stops everything.
- **Run conditions:** a counted run refuses to start from a dirty working tree or without a commit. It writes its full config, seeds and git hash to its folder, and checkpoints so that Ctrl+C loses nothing.
- **Seed 0** is the dev and trial layout, never counted.

## 9. The 10,000-point follow-up (declared, not in the verdict)

During Stage 3, whenever the laptop is free, the same locked rules run at 10,000 points:
- 1 start, G = 2.00, on layouts 1–3;
- 2 τ_θ = 292,829 bins;
- the batched hold test;
- T_return 366 bins, follow-up L 549 bins.

Its result is reported beside the 2a verdict and does not change it.

## 10. Cost (with the ×1.5 margin; 3 workers, no 4th)

About **65–86 hours on 3 workers, about 7–9 nights**, at 2,000 + 5,000 points with the batched hold test (`STAGE2_SPEC.md` §21–§22). The 10,000-point follow-up adds about 6–7 nights. The main run starts only after the [another project] pause, and the author starts it.

## 11. Decided after seeing dev data (stated openly)

- **Target 0.45, not 0.40** (6 Nov, OQ-108): after the 200-tail screen on seed 0, where 0.40 held about 89% of tails.
- **The run length at 2,000 points: 3.5 τ_θ, not 2** (7 Nov, OQ-111 option 1 and OQ-112).
  - The start check on seed 0 (`reports/STAGE2A_STARTCHECK_2026-11-07.md`) showed G 1.00 and G 1.45 light up late, then head to the same thresholds as G 2.00, without settling within 2 τ_θ.
  - Fitted on that one layout, 3 τ_θ would just suffice. 3.5 τ_θ is a margin against slower layouts.
- **P4 counted over the settled half only** (7 Nov, OQ-111 option 1): at G 1.00 on seed 0, 4% of points touched the floor during the quiet start.
- Seed 0 never counts. The counted layouts 1–3 have never been run with A6.

## 12. Amendments

None.

## 13. History (the draft)

- **28 Oct 2026:** outline (OQ-74 to OQ-79).
- **2 Nov:** rewritten. The background must hold without pokes; the edge moved to the response to a poke; B2 joined A6 (`STAGE2_SPEC.md` §12).
- **4 Nov:** OQ-97, OQ-98, OQ-100, OQ-101 decided; a luck-fail review.
- **5 Nov:** the anti-cheat guard (OQ-103); saved firings (OQ-104); one target and uniform scattering kept (OQ-105).
- **6 Nov:** target 0.45 (OQ-108). 98% per tail proven (OQ-109).
- **7 Nov:**
  - the plan and the OQ-110 choices (`STAGE2_SPEC.md` §20–§21);
  - the start check, then OQ-111 and OQ-112 (§22–§23);
  - **locked**.
