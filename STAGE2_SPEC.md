# STAGE2_SPEC.md — Project Sage, Stage 2

Started 28 October 2026, on git branch `stage2`. **`master` stays exactly as Stage 1 ended** (commit `d1b4465`, official Stage 1 verdict **FAIL**). Stage 1's code, rules and results stay frozen: `CLAUDE.md` (Stage 1 spec, §0–§15.7), `PREREGISTRATION.md` (approved 20 Oct 2026, frozen) and `reports/VERDICT.md` are not changed by Stage 2.

Roles and standing rules are those of `CLAUDE.md` §0 and §1. In particular: nothing is authored beyond the approved whitelist; stop at any ambiguity, record it in `OPEN_QUESTIONS.md` and raise it; ask the author before any job over 20 minutes; no tuning to obtain a result.

**Standing rules changed 29 Oct 2026 (§8):** overnight runs are now allowed (replacing "daytime runs only"); and every decision raised comes with 2–3 suggestions (at least 1), each with a one-line reason.

## 1. Decisions approved by the author, 28 Oct 2026 (verbatim)

- A1–A5 unchanged for Stage 2. (For Stage 3 only: inner regions mirrored left/right so the two outputs are equal. Not now.)
- Stage 2 runs in two steps: 2a self-steadying alone, tested; then 2b living threads + growth.
- A6 (proposed): self-steadying. Each point keeps a slow running average of its own firing rate (every firing counts, poked or not). Above its target, its threshold rises a little; below, it falls a little. One shared target for all points, declared before any Stage 2 run, never tuned. Thresholds have a floor and a ceiling. The rule is slow and keeps running during the undriven tail (no special test mode). Thresholds start at their Stage 1 values (θ_i, 50–150%).

Stage 2a adds TWO new whitelist items, **A6 and B2** (changed 7 Nov 2026, §20; it read "exactly ONE new whitelist item, A6"). Both take effect only at the rule book lock, once the author approves their numbers. Until then each may be switched on in dev runs only (non-reportable, never counted).

## 2. Whitelist

Stage 1's whitelist (`CLAUDE.md` §1a: A1–A5, A3 as amended by §15 D1) applies unchanged.

**A6 — self-steadying points. STATUS: ON THE WHITELIST since the lock, 7 Nov 2026** (`STAGE2A_RULEBOOK.md` §2: target 0.45, τ_θ 10,000, τ_rate 25, floor 0.25, ceiling 4). Its form was approved on 28 Oct 2026 (OQ-74 to OQ-77, §6) and its numbers on 7 Nov (OQ-78). Built behind the config switch `homeostasis.enabled` (default `false`). *(Until the lock this read: "PROPOSED, not approved".)*

**B2 — tired threads. STATUS: ON THE WHITELIST since the lock, 7 Nov 2026** (use 0.5, recovery 3 rest periods; `STAGE2A_RULEBOOK.md` §2). It joined with A6 (design session, the author approved, 7 Nov 2026, §20). The two lines below describe the state before the lock.
- It takes effect with A6 at the lock, at numbers approved then. Proposed: use 0.5 and recovery over 3 rest periods (OQ-91).
- Until the lock it stays a dev-only switch (`[tiring]`, off by default); `runner.check_mechanisms_allowed` is unchanged.
- The form as built: §7.2. B1 (calming points) is not on the whitelist.

### 2.1 The rule as built (form approved 28 Oct 2026: OQ-76, OQ-77)

Every step, after the firing decision (step 5 of `CLAUDE.md` §4.15), every point updates two numbers of its own, using only whether it fired this step:

1. **Its running firing rate** r_i, an exponential running average in firings per time unit:
   r_i ← r_i · (1 − dt/τ_rate) + (1/τ_rate if the point fired this step, else 0).
   Every firing counts, poked or not. A blocked poke is not a firing. r_i starts at 0.
2. **Its threshold** θ_i, which rises when r_i is above the shared target r* and falls when below, in proportion to the relative gap:
   θ_i ← θ_i · (1 + (dt/τ_θ) · (r_i − r*) / r*),
   then held inside [floor × θ, ceiling × θ] (θ = 1, the nominal threshold). The new value is used from the next step.

- Thresholds start at their Stage 1 values θ_i (uniform in [0.5, 1.5] × θ, part of the layout). The layout values are never changed; the moving thresholds are kept separately.
- The rule runs in the driven phase and in the undriven tail alike. There is no special mode.
- The strike strength stays A = G × θ (nominal), as in Stage 1.
- A6 is built for `excitable` mode only (OQ-75).
- With A6 off the substrate is Stage 1 exactly, bit for bit (tested).

Five numbers: the target r*, the threshold timescale τ_θ, the averaging window τ_rate, the floor and the ceiling. **None is locked.** Proposed: r* = 0.40 / 0.16 / 0.08 per time unit at 2,000 / 5,000 / 10,000 points (its principle, predicted m = 0.975 at each size, is approved: OQ-74); τ_θ = 10,000 and τ_rate = 25 time units; floor 0.25 × θ, ceiling 4 × θ (OQ-78). Proposals with reasons: `reports/STAGE2A_PROPOSAL_2026-10-28.md` §2.

### 2.2 What is stored

Snapshot format 4 saves each point's current threshold, its running rate and its floor/ceiling counts, and the A6 settings; a run refuses a snapshot taken with other A6 settings. Format 3 (Stage 1) snapshots still load into a run with A6 off.

## 3. Stage 2a work items (28 Oct 2026)

1. Build A6 behind a config switch; with it OFF every result bitwise identical to Stage 1; tests for determinism, snapshot/replay including each point's average and threshold, floor/ceiling, and locality. — **Done** (`sage/sim.py`, `sage/config.py`, `sage/snapshot.py`, `sage/runner.py`; `tests/test_homeostasis.py`).
2. Propose the numbers (target, speed, averaging window, floor and ceiling, run length and cost). — **Proposed, not locked:** `reports/STAGE2A_PROPOSAL_2026-10-28.md` §2.
3. Short dev-only runs at 2,000 points (non-reportable, under 20 minutes). — **Done:** `reports/STAGE2A_PROPOSAL_2026-10-28.md` §3. Nothing there counts.
4. Draft (do not lock) a Stage 2a rule book outline. — **Draft:** `STAGE2A_RULEBOOK_DRAFT.md`.

Second message, 28 Oct 2026 (§6):

0. The long-running background task. — **Done.** It was the leftover watcher from the 26 Oct re-finalisation of the 3 C2 linear scaled runs: a Claude Code session shell loop (task `badi5jo21`) waiting for three "done in" lines that the finished job never printed. The re-finalisation itself had finished on 26 Oct (20:06–20:07; all three `measurement.json` written) and the official verdict was built from it. Nothing depends on the watcher; stopped 28 Oct. Two other leftover `tail | grep` watchers from 26 Oct belong to the separate [another project]-ai` project; not touched.
5. Real-speed dev test of the alternation (OQ-79). — `scripts/stage2a_realspeed_2026_10_28.py`, smoke-tested on tiny lengths. **Done** 28 Oct 2026, 20:31–22:28 (117 minutes; the author's go-ahead to exceed the 1-hour pre-approval). Report: `reports/STAGE2A_REALSPEED_2026-10-28.md`. In short: the alternation persists at the proposed speed (rhythm about 31% of the time, cycle about 0.13 τ_θ); per-point rates within 10% of target for 83–86% of points; tails from 15 stops: 12 in silence all die, 2 in rhythm hold, 1 in rhythm classed slow fade (full-strength rhythm, then collapse); frozen thresholds: both states stable at 11 of 15 threshold sets.

## 4. Open questions for Stage 2a

OQ-74 to OQ-79 in `OPEN_QUESTIONS.md` §8b. OQ-74 to OQ-77 answered 28 Oct 2026 (§6); OQ-78 and OQ-79 open. OQ-79 reports the main dev finding: the self-steadied state alternates between network-wide rhythm and silence, and no slow fade was seen.

## 5. Guards

- `runner._A6_AWAITING_APPROVAL = True`: a run with A6 on is refused unless it is a dev run and not reportable (`runner.check_a6_allowed`).
- **Since the lock (7 Nov 2026):** `runner._A6_AWAITING_APPROVAL = False`. A run that is not a dev run may use A6 and B2 only at the locked numbers (`sage/stage2a_lock.py`; `runner.check_a6_allowed`, `runner.check_mechanisms_allowed`). B1 (calming) stays dev-only.
- The baseline config carries `homeostasis.enabled = false` and none of the five numbers; the config refuses `enabled = true` unless all five are given, the floor and ceiling enclose [0.5, 1.5] × θ, and the mode is `excitable`.

## 6. Decisions, 28 Oct 2026 (second message: the design session's reply to the Stage 2a proposal)

The author's decisions, recorded verbatim.

> 0. A background task has been running for about 2 days (something like "three re-finalisations"). Identify it. If it is the leftover watcher or script from the 27 Oct re-finalisation (already complete), stop it, confirm nothing depends on it, and report. If it is anything else, report before stopping it.
>
> 1. OQ-74, OQ-75, OQ-76, OQ-77: approved as you recommend. The target is ONE principle (predicted m = 0.975), applied at each size.
> 2. OQ-78: NOT approved yet. Numbers stay unlocked.
> 3. OQ-79, design session reading: the alternation looks like Stage 1's sharp transition showing through. A slow controller on a cliff-like transition swings across it instead of sitting on it. Before anything else, test this at the real speed:
>    - Dev runs only (non-reportable), 2,000 points, seed 0, A6 with the proposed numbers and NO speed-up (tau_theta = 10,000), starting G = 1.25, 1.6 and 2.0, run to 2 x tau_theta. Pre-approved up to 1 hour total; if longer, ask first.
>    - Report: does the alternation persist? Its period compared with tau_theta; the share of time in rhythm; the firing-rate spread across points.
>    - Stop the pokes at 5 evenly spaced moments in the settled phase (from snapshots, not new runs), and report the tail class each time.
>    - Diagnostic only, no new rule: at the settled thresholds, frozen, does the network show two stable states (rhythm or silence) depending on how it starts?
> 4. Do not lock anything or start any reportable run. Commit and push. Short report: plain-words summary first, every term explained, decisions as yes/no.

What follows from them:

- **The form of A6 as built (§2.1) is approved:** one target per size from one principle (OQ-74 (a): r* = 40 × r_poke / N0, predicted m = 0.975), no linear-mode A6 control (OQ-75: the comparison is A6 off), the proportional relative rule (OQ-76 (a)), and the mechanics 1–4 (OQ-77). **A6 is still not on the whitelist:** its numbers (OQ-78) are not approved, so `runner._A6_AWAITING_APPROVAL` stays `True`.
- **Item 0:** see §3 item 0.
- **Item 3, the real-speed test:** `scripts/stage2a_realspeed_2026_10_28.py`, §3 item 5.

## 7. Candidate mechanisms B1 and B2 — decisions, 28 Oct 2026 (third message)

The author's decisions, recorded verbatim.

> Real-speed report received, thank you. The author's decisions, 28 Oct 2026; record in STAGE2_SPEC.md and OPEN_QUESTIONS.md. No number is locked; no reportable runs; nothing authored beyond the whitelist except dev-only switches below, off by default.
>
> Finding accepted: at fixed thresholds the substrate is bistable (silence or network-wide rhythm), so a slow threshold controller swings across the transition instead of sitting on it.
>
> Build two candidate mechanisms as dev-only switches (OFF = bitwise Stage 1 / Stage 2a), with tests:
> (B1) Calming points. A fixed fraction of points, drawn once from the geometry stream (use the existing type hook), are calming. Note: activation uses |p_J|, so an inverted strike would still excite; do NOT use sign. Instead, when a calming point fires, every point its strike reaches above a small amplitude is made harder to fire for a short time (threshold raised by a fraction, decaying back). Propose the form and numbers from stated principles (e.g. the share of inhibitory neurons in cortex, about 20%, marked to verify).
> (B2) Tired threads. Each thread carries a resource in [0, 1]. A firing sent down it is scaled by the resource; each firing uses up a fraction, which recovers with a time constant. Propose numbers from a stated principle (e.g. recovery over a few rest periods).
>
> Tests, dev only, 2,000 points, seed 0, A6 OFF first:
> - For each mechanism alone (and both together), sweep G and run the frozen-parameter bistability test (start from silence and from rhythm). Does it remove the two stable states? Does a slow-fade band appear, and how wide?
> - To guard against tuning: run each mechanism at its proposed numbers and at half and double each one. Report whether the effect holds across that range, not just at one setting.
> - Then, for the best candidate, one A6-on run at real speed: does the swing disappear?
> Ask before more than 1 hour of compute in total. Commit, push, short report: plain words first, every term explained, decisions as yes/no.

**Neither B1 nor B2 is on the whitelist.** Both are dev-only switches, `[calming]` and `[tiring]` in the config, off by default (`enabled = false`; their numbers are not in any checked-in config). With both off the substrate is Stage 1 / Stage 2a bit for bit (`tests/test_mechanisms.py`, against the Stage 1 fixture). `runner.check_mechanisms_allowed` refuses any run with either on that is not a non-reportable dev run. Both are built for `excitable` mode only. Code: `sage/mechanisms.py`, `sage/sim.py`.

### 7.1 B1, calming points, as built (form proposed; OQ-80, OQ-81)

- **Which points.** One uniform number per point is drawn from the geometry stream right after θ_i (the stream's last Stage 1 draw), so the layout is unchanged; a point is calming if its number is below `fraction`. Calming points are marked in the §13.1 type hook (`point_type` = 1). Sets are nested across fractions (a larger fraction keeps every smaller one's points).
- **A calming point sends no strike** (OQ-80, decided 29 Oct 2026). It decides to fire like any point (threshold, rest, pokes), but nothing is injected into its threads: only the calming effect travels, with the reach and delays of the strike it would have sent. A calming firing therefore uses no thread resource (B2). The 28 Oct as-built reading (strike unchanged, calming added) is kept as the switch `calming.strike_excites = true`, not tested in the sweeps.
- **Who is reached.** Measured, not assumed: each calming point's strike is followed alone through the passive substrate (every other point passive, as in the T2 own-echo test). Point j is reached if the lone strike ever makes j's activation exceed `reach_amplitude` × θ; its delay is the first step it does. Linear physics, so one computation per calming point (at unit strike) serves every G: j is reached at G if G × u_j(unit strike) > `reach_amplitude`. Followed until no contact anywhere can exceed the smallest amplitude needed (bound: |p_J| ≤ 2√(E / w_min)).
- **The effect.** Every point keeps a raise h. When a calming point fires, each reached point's h jumps by `raise` at its delay; h decays as h ← h · exp(−dt / (`duration_rest_periods` × rest period)). A point fires only if u > θ_i (1 + h). Raises from several calming firings add. Pokes still make a point fire (as in §4.11); the raise only changes the threshold test.

### 7.2 B2, tired threads, as built (OQ-82)

- Each thread carries a resource r in [0, 1], starting at 1, shared by both directions (both hosts).
- Each step r first recovers: r ← 1 − (1 − r) · exp(−dt / (`recovery_rest_periods` × rest period)).
- A firing (poked or not) sends A · σ · r down each of the point's connected threads, using r as it stood at the start of the step.
- After the step's firings, r ← r · (1 − `use_fraction`) once for every host that fired.

### 7.3 Proposed numbers (none locked)

| Number | Proposal | Principle | Tested at |
|---|---|---|---|
| B1 `fraction` | 0.20 | the share of inhibitory neurons in cortex, about 20% (**to verify**) | 0.10, 0.40 |
| B1 `reach_amplitude` | 0.1 × θ | "a small amplitude": a tenth of the nominal firing threshold; a wave weaker than that is not counted as reaching | 0.05, 0.2 |
| B1 `raise` | 0.5 | a clear but partial effect: a calmed point needs 50% more input to fire; no principle fixes this number more tightly (a convention, so the half/double test matters most here) | 0.25, 1.0 |
| B1 `duration_rest_periods` | 1 rest period | "a short time": the substrate's own recovery time after a firing | 0.5, 2 |
| B2 `use_fraction` | 0.5 | a firing uses half the resource: two quick firings leave a quarter. Release fractions of about 0.5 are typical of depressing cortical synapses (**to verify**) | 0.25, 1.0 |
| B2 `recovery_rest_periods` | 3 rest periods | "recovery over a few rest periods": 3 rest periods = 15 bins. A point firing at the A6 target rate (about every 21 bins at 2,000 points) finds its threads about 86% recovered; in the rhythm (a firing about every 6 bins) they sit near 50% | 1.5, 6 |

### 7.4 The test, as declared before any sweep (OQ-83)

`scripts/stage2a_b1b2_2026_10_29.py`. N0 = 2,000, seed 0, A6 off. For each setting and G, the same network and pokes from two starts:
- **silent:** no waves, no rest counters; mechanism state at rest.
- **rhythm:** the waves of a network-wide rhythm (plain Stage 1 at G = 3.0 after 300 driven bins), scaled by G / 3.0; mechanism state at rest.

Each start is driven for 2,000 bins, then its tail is run (Stage 1 classes; stopped early once decided, at most 2,000 bins).
- **End state:** rhythm if the 12-bin mean activity is at least 2% of N0 in more than half of the last 500 driven bins.
- **Two stable states:** the silent start ends silent and the rhythm start ends in rhythm.
- **Grid:** G = 1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10; then 3 more values inside every interval where either start's outcome changes.
- **Activity levels are reported too,** because tired threads may give in-between levels that the 2% label calls "rhythm".

### 7.5 Status

Built and tested (`tests/test_mechanisms.py`); the sweep script was smoke-tested on tiny lengths. OQ-80 to OQ-84 answered 29 Oct (§8). Part 1 approved; the author starts it (`python scripts/stage2a_b1b2_2026_10_29.py part1`). Parts 2 and 3 follow after Claude Code reads Part 1.

**Part 1 done 29 Oct** (`reports/STAGE2A_B1B2_PART1_2026-10-29.md`): no setting, plain Stage 1 included, showed two stable states at fixed Stage 1 thresholds; B2 and B1 + B2 turn the edge into a gradual ramp and widen the slow-fade band. Parts 2 and 3 wait on OQ-85 to OQ-87.

**Tonight's work done 29 Oct** (`reports/STAGE2A_B1B2_PART3_2026-10-29.md`):
- With B1 + B2 and with B2 alone, A6 no longer swings: one steady level near the target rate.
- No threshold set tested held two states. On the 28 Oct thresholds with B1 + B2, every rhythm start died.
- But every tail holds (self-sustaining), while m_direct is 0.978–0.981.
- Part 2 waits on OQ-88 to OQ-90.

**OQ-88 to OQ-90 answered 29 Oct** (§10). The 30 Oct night is built: `python scripts/stage2a_b2_2026_10_30.py night`. Run 30 Oct; report `reports/STAGE2A_B2_NIGHT_2026-10-30.md`; OQ-91 to OQ-93 raised.

## 8. Decisions, 29 Oct 2026

The author's decisions, recorded verbatim.

> - OQ-80: calming points send NO excitatory strike; when one fires, only the calming effect travels (same reach and delays as measured). Keep the as-built version only as a switch, not tested now. If you see a strong reason against this, say so in your next report with 2–3 alternatives.
> - OQ-81, OQ-82, OQ-83: approved as you recommend.
> - OQ-84: Part 1 approved. Overnight runs are now allowed (update the standing rule). The author starts Part 1 himself tonight. Then Parts 2 and 3 after you read Part 1.
> - Standing rule from now on: for every decision you raise, include 2–3 suggestions (at least 1) with a one-line reason each.

What follows:
- **B1** (§7.1): a calming firing injects nothing; `calming.strike_excites` (required when calming is on) selects the reading, false in every sweep. A poked calming point fires and sends no strike either. A calming firing uses no thread resource.
- **Standing rules** (top of this file): overnight runs allowed; every decision raised carries 2–3 suggestions with a one-line reason each.
- **Part 1** (OQ-84): `python scripts/stage2a_b1b2_2026_10_29.py part1`, started by the author. It saves after every G and can be stopped and started again. Parts 2 and 3 are planned after Part 1 is read.

## 9. Decisions, 29 Oct 2026 (after the Part 1 report)

The author's decisions, recorded verbatim.

> - Correction noted: plain Stage 1 thresholds show no bistability; the two stable states appear only at A6-shaped thresholds.
> - OQ-85: option 1 (both the frozen re-test with B1+B2 on the 15 saved threshold sets, and the frozen test at Part 3's own settled thresholds).
> - OQ-86: option 3, Part 3 run separately with B1+B2 and with B2 alone, each followed by its frozen test.
> - OQ-87: option 1, wait for Part 3.

### 9.1 As built (DEV ONLY; nothing counts; no number locked)

One command, `python scripts/stage2a_b1b2_2026_10_29.py tonight`. It runs these steps in order, each skipping what is already done, so it can be stopped (Ctrl+C) and started again:

1. **Control.** Two of the 28 Oct frozen starts are re-run through the new code with B1 / B2 off:
   - G = 2.0, stop 2, silent: ignited on 28 Oct;
   - G = 1.25, stop 4, rhythm: died on 28 Oct.

   Both must match the 28 Oct results exactly, or nothing else runs. Checked at full length on 29 Oct: exact match.
2. **Frozen re-test with B1 + B2** (OQ-85, first half). Every one of the 28 Oct frozen starts (15 threshold sets × 2 starts, 5,000 bins, pokes on) is re-run with B1 + B2 on at the proposed numbers:
   - the same stop snapshot, rhythm wave state and poke sequence as on 28 Oct;
   - B1 / B2 state at rest at each start (§7.4).
3. **Part 3** (OQ-86). One A6-on real-speed run (2 τ_θ) with B1 + B2, and one with B2 alone:
   - G = 2.0 and the proposed A6 numbers;
   - stop snapshots at the 5 settled-phase moments, as on 28 Oct;
   - a checkpoint every 10,000 bins.
4. **After each Part 3 run:**
   - 5 undriven tails from its stops (A6 on, as on 28 Oct);
   - the frozen test at its 5 stops (OQ-85, second half), silent and rhythm starts.

   The rhythm wave state is taken, in this order of preference:
   - the run's own last rhythm moment, checked every 2,000 settled-phase bins;
   - else its last stop in rhythm;
   - else the other Part 3 run's state;
   - else the 28 Oct G = 2.0 rhythm state.

   Which one was used is recorded.
5. `runs/stage2a_b1b2_2026-10-29/tonight_summary.json`.

Choices made in building this, open to change:
- **G = 2.0 for Part 3:** of the three 28 Oct G values, it is the nearest to the mechanisms' edges at Stage 1 thresholds.
- **B1 / B2 state at rest** at every frozen start (§7.4).
- **The order of rhythm sources** above.

Code:
- `snapshot.transplant_state` (dev only): copies named parts of a snapshot into a run with other B1 / B2 settings; the layout must match.
- `scripts/stage2a_frozen.py`: the frozen start and the resumable drive.
- Tests: `tests/test_stage2a_frozen.py`.

## 10. Decisions, 29 Oct 2026 (after the Part 3 report)

The author's decisions, recorded verbatim. Dev-only; nothing locked.

> - OQ-88: option 1. B2 alone goes forward: half and double each of its 2 numbers, each with an A6 real-speed run; plus the 25-minute re-test of the 28 Oct thresholds with B2 alone. B1 stays built (switch off) for possible later use.
> - OQ-89: options 1 and 3, both with B2 alone. (1) Raise the settled thresholds by x1.05, x1.1, x1.2, x1.4 and run tails until one stops holding. (3) Re-run Part 3 with target 0.2 (dev only), with tails and frozen tests. Also add: the share of tail firing that comes from points which also fired in the last 100 driven bins versus new points (is the hum the same group repeating?).
> - OQ-90: option 1, leave it.
>
> Order tonight's work so the OQ-89 runs finish first (they are shortest and matter most). One resumable command, total time estimate.

### 10.1 As built (DEV ONLY; nothing counts; no number locked)

One command: `python scripts/stage2a_b2_2026_10_30.py night`.
- It runs on 3 worker processes.
- Every job writes its own output file and is skipped once that file exists. The long A6 runs also checkpoint every 10,000 bins.
- Ctrl+C stops it safely, and the same command resumes.
- Jobs run in priority order: a later step's long runs wait until no earlier-step job is left. Its short jobs may use a worker that would otherwise sit idle.

Steps, in order:

0. **Checks.** If any fails, everything stops.
   - One 28 Oct frozen start (G = 1.25, stop 4, rhythm start), with B1 / B2 off, must match 28 Oct exactly.
   - The 5 tails of the 29 Oct B2 run are re-run; class, onset and firing count must match exactly.
1. **OQ-89, B2 alone, G = 2.0.**
   - **(1) Threshold ladder.** At each of the 29 Oct B2 run's 5 stops:
     - every threshold × 1.0, 1.05, 1.1, 1.2, 1.4;
     - A6 frozen (gain 0), pokes off, a 2,000-bin tail.

     "Until one stops holding": if × 1.4 still holds at a stop, × 2.0 runs there, then × 2.8 if × 2.0 holds too. The × 1.0 rung is the frozen-A6 reference. The tails start at the stop moment itself, with the stop's waves.
   - **(3) Part 3 again with A6 target 0.2,** otherwise as on 29 Oct:
     - 2 τ_θ at real speed;
     - 5 tails with A6 on;
     - the frozen test at 5 stops. The rhythm start uses the run's own last rhythm moment, else its last stop in rhythm, else the 29 Oct B2 run's.
   - **The group question.** For each tail: the share of its firings from points that also fired in the last 100 driven bins, against new points, overall and per tail quarter (`stage2a_frozen.composition`). Also reported:
     - the same share between two consecutive 100-bin driven windows, for reference;
     - how many points fire;
     - the share from the busiest 10%.

     Where the counts come from:
     - New runs record the counts as they go (`drive_resumable(pre_window=100)`).
     - For the 29 Oct B2 run, the stretch from each stop to the next is replayed from the saved stop, and checked bit for bit against the saved run (firings per bin and stop state). This gives stops 2–5. Stop 1 has no earlier snapshot, so it has no record.
2. **OQ-88, B2 alone,** with each of its 2 numbers at × 0.5 and × 2 (use fraction 0.25 / 1.0; recovery 1.5 / 6 rest periods):
   - one A6 real-speed run per variant (target 0.4), with 5 tails and the frozen test at 5 stops;
   - the 28 Oct frozen re-test with B2 alone (30 starts);
   - per variant, the Part 1 sweep (A6 off, coarse G plus one refinement round), as planned in OQ-87 option 1.
3. `runs/stage2a_b2_2026-10-30/night_summary.json`.

Choices made in building this, open to change:
- The ladder tails start at the stop moment, with the waves as they were.
- The ladder extends by × 2.0 and × 2.8.
- The OQ-88 variant runs also get the tails and frozen tests (about 40 worker-minutes each).
- B1 is untouched and stays off.

Code:
- `scripts/stage2a_b2_2026_10_30.py`;
- `scripts/stage2a_frozen.py` (`pre_window`, `composition`, `pick`, `schedule`);
- `stage2a_b1b2_2026_10_29.frozen_start` gains an optional `a6` (other A6 numbers; default unchanged).
- Tests: `tests/test_stage2a_night2.py`.

## 11. Decisions, 30 Oct 2026 (after the 30 Oct night report)

The author's decisions, recorded verbatim. Dev only; nothing locked.

> - OQ-91: option 1, keep B2 base numbers (use 0.5, recovery 3).
> - OQ-93: option 1, accepted.
>
> Design direction from the author (to be written into the Stage 2a rule book later, not yet): once lit, Sage should keep a low, spread-out background hum that never goes out on its own (pokes are events, not life support). The edge moves from the whole activity to the RESPONSE to a poke: a poke's extra activity should spread, linger, and slowly fade back to the background.
>
> OQ-92, tonight's work (B2 alone, A6 real speed, seed 0, 2,000 points), targets 0.25, 0.30, 0.35 and 0.40:
> 1. Background: tails as before (5 per stop, 5 stops), plus mean level, fraction of ceiling, and how evenly firing is spread across points and regions.
> 2. Twin-run perturbation test: at each stop, two exact copies of the settled state, one given an extra small burst of pokes (state its size) and one not, both with pokes otherwise unchanged. The extra pokes must not shift any random stream, so the twins are identical apart from the burst. Track the difference in activity over time and where it spreads. Classify it with Stage 1's rule: gone within T_fade = dies; gone later but within 2,000 bins = slow fade; never gone = runaway. Report the decay time and the share of points the difference reached.
> 3. Give 2-3 suggestions for: burst size, how to define "gone" for a difference signal, and how the target should scale across sizes.

**Reasons:**
- **OQ-91:** the result that matters (no swing, no two stable states) held at half and double of both B2 numbers. The base settles within about 25,000 bins at the target rate.
- **OQ-93:** the hum is the whole network firing almost evenly, not one group repeating. This answer needed no new runs.
- **The design direction is not yet a rule.** The Stage 1 tail classes and criteria are unchanged.

**Answered in chat the same day** (the author, 30 Oct 2026):
- "5 per stop" means 5 tails per stop, starting 0, 100, 200, 300 and 400 bins after the stop, with pokes and A6 running in between.
- A6 stays on during the twin test.

### 11.1 As built (DEV ONLY; nothing counts; no number locked)

One command: `python scripts/stage2a_response_2026_10_30.py night`. It runs on 3 workers, each job is skipped once its output exists, and the A6 runs checkpoint. Ctrl+C stops it safely, and the same command resumes.

Setup:
- N0 = 2,000, seed 0, G = 2.0;
- B2 alone at use 0.5 and recovery 3, B1 off;
- A6 at its proposed numbers except the target.

Targets:
- **0.25, 0.30 and 0.35:** one new real-speed run each (2 τ_θ, 5 stops in the second half).
- **0.40:** the 29 Oct B2 run, same settings, reproduced bitwise on 30 Oct.

Checks, before anything else; if either fails, everything stops:
- the 29 Oct stop 1 tail must match;
- the stop 1 control twin must carry on the saved run exactly.

**Background tails.** At each stop, 5 tails start 0, 100, 200, 300 and 400 bins after the stop:
- pokes and A6 run in between;
- each tail is 2,000 bins, pokes off, A6 on;
- the Stage 1 classes apply.

**Background level and spread.** These come from the control twin's 2,000 driven bins at each stop:
- mean firings per bin and fraction of ceiling (ceiling = bin steps ÷ (n_ref + 1) per point per bin);
- across points: CV against the CV random firing would give (1 ÷ √mean count), Gini, the share from the busiest 10%, and silent points;
- per region: firings per point per bin, max ÷ min, and CV.

**Twin test.** At each stop:
- **The twins.** A control twin and three perturbed twins start from the stop snapshot, pokes and A6 on, 2,000 bins.
- **The burst.** Each perturbed twin gets an extra burst of **1, 5 or 25 pokes at the first step**, at distinct input points. For comparison, the background is about 2.4 pokes per bin into 248 input points.
  - The points are drawn from their own generator (seed 20261030, target, stop), and the sizes are nested.
  - The burst sets the engine's poke flags before the first step. The kernel adds its own scheduled pokes and clears every flag after each step.
  - A burst point that is resting is blocked, like any poke. This is reported per burst.
- **Checks.** Each perturbed twin's random stream must equal the control's at the end. At stops 1–4 the control twin must equal the saved run.
- **"Gone",** as built: the Stage 1 tail rule applied to the difference. A 10-bin stretch is difference-quiet if at most 1% of N0 distinct points fire differently in it; "fire differently" means the point's firing count in a bin differs between the twins.
  - **dies:** first difference-quiet stretch within T_fade = 40 bins (the Stage 1 passive fade time at N0 = 2,000);
  - **slow fade:** later, within 2,000 bins;
  - **runaway:** never.
- **Also reported, so other definitions of "gone" can be applied later:**
  - whether it is gone for good, and from which bin;
  - the share of points reached, and when, overall and by region;
  - extra firings at 10, 40, 200, 1,000 and 2,000 bins;
  - the late level of difference against a "decorrelated" reference (the control's first half against its second half);
  - whether the twins' states are bitwise identical again at the end.
- **Saved data:** the full event lists of every twin.

Code:
- `scripts/stage2a_twins.py`, `scripts/stage2a_response_2026_10_30.py`;
- tests: `tests/test_stage2a_twins.py`.

**Run 30 Oct;** report `reports/STAGE2A_RESPONSE_2026-10-30.md`; OQ-94 to OQ-96 raised.
- **Note on "gone":** as built, it is the first difference-quiet stretch (the Stage 1 tail reading). For a difference that starts small, this reports "gone at bin 0" before the difference has grown. Read `fully_gone_from_bin` instead (quiet from that bin to the end). OQ-94 proposes the fix.

## 12. Decisions, 30 Oct 2026 (after the response report), built 2 Nov 2026

The author's decisions, recorded verbatim. Dev only; nothing locked yet.

> - OQ-95: option 1, target 0.40.
> - OQ-96: option 1, same per-point target at every size; check it at 5,000 points (seed 0): background tails (5 per stop, 5 stops) and spread.
> - OQ-94: option 1, 200 bursts (single poke and 5 pokes) at target 0.40 at 2,000 points; report the averaged extra activity over time and when it returns inside the background's natural spread. Fix the "gone" rule (quiet from some bin to the end). Pattern divergence (chaos) is measured and reported, not a pass/fail rule.
> - Direction for the Stage 2a rule book (draft now, do not lock): pass conditions are (1) the background holds without pokes, not saturated, evenly spread; (2) a burst's extra activity returns to background within a declared time (no runaway); (3) no swing and no two stable states; all on seeds 1-3 at 2,000 / 5,000 / 10,000 points, with A6 off (Stage 1) as the comparison. Chaos is reported. Give 2-3 suggestions for the declared return time and anything else the draft needs, plus a cost estimate, trimmed where honest.
>
> Order: OQ-94 first, then the 5,000-point check.

**Reasons:**
- **OQ-95:** 0.40 was the only target tried whose background nearly never went out (24 of 25 tails held), and it is the proposed number already.
- **OQ-96:** with A6 each point holds its own rate and the pokes make about 2% of firing. So the per-point target is what carries over between sizes, not OQ-74's 1/N0 scaling.
- **OQ-94:** the pattern of which points fire is "runaway" for every setting tried (chaos), so it cannot locate an edge. The amount of extra activity can.

### 12.1 The "gone" rule for a difference (fixed 2 Nov 2026)

`stage2a_twins.difference` now classes a difference by the bin from which it is quiet to the end, not by its first quiet stretch:
- **dies:** quiet for good within T_fade;
- **slow fade:** quiet for good later;
- **runaway:** never quiet for good.

The first quiet stretch is kept as `first_quiet_bin`, for information. Re-reading the 30 Oct second night with this rule (from its stored `fully_gone_from_bin`): every one of the 55 effective bursts is runaway, and the 5 blocked single pokes are "dies" at bin 0 (no difference at all).

### 12.2 As built (DEV ONLY; nothing counts; no number locked)

One command: `python scripts/stage2a_night_2026_11_02.py night`. It runs on 3 workers, and each job is skipped once its output exists. The 5,000-point A6 run checkpoints every 10,000 bins; a stopped burst job restarts from its beginning.

**OQ-94, 2,000 points**, the 29 Oct B2 run (target 0.40, seed 0, G = 2.0):
- **The control:** at each of its 5 stops, the run carries on as the control (pokes and A6 on, 4,300 bins).
- **The branches:** at 40 moments per stop, 100 bins apart (200 in all), two branches start from the control's exact state, with 1 and 5 extra pokes at the first step.
  - The single poke is the first of the 5, at input points drawn from their own generator (seed 20261102, stop, moment).
  - Each branch runs 300 bins and is compared with the control over the same bins.
  - At most about 4 state copies are on disk at once.
- **Checks;** any failure stops everything:
  - a branch with no burst equals the control bitwise, at every stop;
  - every branch's random stream equals the control's;
  - at stops 1–4 the control equals the saved run.

  The stop 1 job runs first and gates the rest.
- **Reported per burst size,** over all 200 bursts and over those whose burst fired:
  - the mean extra firings per bin;
  - per 10-bin window: the mean and the burst-to-burst 95% t interval, and the background band;
  - when the mean returns for good inside each band;
  - the total extra firings in bins 0–3, 3–10 and 10–300;
  - the pattern divergence (reported only).
- **The background band,** as built: the central 95% of 2,000 averages, each the mean over 200 differences between the control's segment after one moment and that after another moment drawn at random (never itself). This is "the background's natural spread" for an average of 200.

  The burst-to-burst interval is reported next to it. Which one the rule book uses is open (`STAGE2A_RULEBOOK_DRAFT.md` §6).

**OQ-96, 5,000 points,** seed 0, the same per-point target 0.40 (B2 base, G = 2.0):
- one A6 real-speed run, 2 τ_θ (227,908 bins);
- at each of its 5 stops, 5 background tails (starting 0, 100, 200, 300, 400 bins after the stop; T_fade = 53 bins, from the frozen passive-fade file);
- the spread over the 2,000 driven bins after each stop;
- the 2,000-point target-0.40 results alongside, for comparison.

The 5,000-point run starts once the stop 1 check has passed, next to the remaining burst jobs; OQ-94 still ends first.

**The rule book draft:** `STAGE2A_RULEBOOK_DRAFT.md`, rewritten from the 28 Oct outline to the 30 Oct direction (DRAFT, not locked).

**Run 2–3 Nov;** report `reports/STAGE2A_NIGHT_2026-11-02.md`; OQ-97 and OQ-98 raised.
- **Fix, 4 Nov:** `stage2a_twins.background_band` gave a band about √2 too narrow (partners resampled from the same segments). It now uses the spread of one background-only difference from random pairs, × t ÷ √k. A test checks it against simulated averages of independent differences. The summary was rebuilt from saved data; the burst-to-burst interval was not affected.
- **Added, 4 Nov:** a split-half check in the summary (alternate moments): replicated excursions and the halves' correlation, plus the smallest detectable extra per bin after bin 40.

Code:
- `scripts/stage2a_twins.py` (`burst_train`, `window_sums`, `gone_for_good`, `burst_interval`, `background_band`; the `difference` fix);
- `scripts/stage2a_night_2026_11_02.py`;
- tests: `tests/test_stage2a_twins.py`.

## 13. Decisions and review request, 4 Nov 2026 (design session; the author's approvals)

Recorded verbatim. Dev only; the rule book is not locked.

> Design session — please review before we lock the Stage 2a rule book. Do NOT lock yet.
>
> Approved by the author:
> - OQ-97: option 1 (lingering in amount reported, not required) + option 3 (per-region activity from saved runs, report-only). Skip option 2.
> - OQ-98: option 1 (burst-to-burst interval, a window counts only if both halves agree on the same side).
>
> Problem raised by the design session (please check it):
> The proposed hold rule "at least 24 of 25 tails hold" may be unfair. Observed hold rate is about 24/25 (~96%) at both 2,000 and 5,000 points. If the true per-tail hold rate is 0.96, binomial maths gives P(at least 24/25) ≈ 0.736, so ~26% chance of failing one condition by luck. Across 5 conditions (3 starting strengths at 2,000 + 5,000 + 10,000), P(all pass) ≈ 0.736^5 ≈ 0.22, so ~78% chance of an overall FAIL by luck alone. Please verify this maths, including whether the 5 conditions are really independent and whether the hold rate differs by condition or size.
>
> Design session's suggested options:
> 1. Accept ~96% as "holds" and set a rule a 96% Sage reliably passes, e.g. at least 21/25 (luck-fail ≈ 0.3% per condition, ≈ 1.4% across 5).
> 2. Keep the author's strict vision ("the hum never goes out once lit"): improve Sage BEFORE the lock until it truly holds ~25/25, then lock.
>
> Please:
> - Check the maths above and both options; say what you'd change.
> - Give your own 2–3 suggestions (e.g. more tails per condition, pooling, a stated minimum true hold rate with a matching rule), each with cost in worker-hours/nights.
> - Any choice must be justified by what "holds" should mean, not tuned to the results we've already seen.
> - Also check the other draft rules (evenness, swing, return time) for the same luck-fail problem.
>
> Also approved (separate, must not touch the stage2 branch or any running test):
> - 2b is folded into Stage 3; Stage 3 is built in a separate git worktree/branch while the 2a test runs; a live interaction window is part of Stage 3 (the author designs it; teacher only, never a dictionary; ~2,000 points live).
> - You may start a STAGE3_SPEC draft only (world, hunger, damage ladder, living threads; growth only if needed; mirrored inner regions). No code. 2-3 suggestions per decision.
>
> Report back short, in plain language.

**What was done (4 Nov 2026):**
- **The review:** `reports/STAGE2A_RULEBOOK_REVIEW_2026-11-04.md`. No runs; nothing changed in any rule. Raised OQ-100 (the hold rule) and OQ-101 (the levels and margins of the other rules).
- **OQ-97 option 3 cannot be done from the saved runs.** The burst runs saved network-wide counts only. Raised as OQ-99 rather than adopting a reading.
- **Stage 2's two steps (§1):** 2b (living threads + growth) is now part of Stage 3. Stage 2 is 2a only.
- **Stage 3:** a draft spec only, on branch `stage3` in its own worktree (`~/sage-stage3`). Nothing on `stage2` depends on it.

## 14. Decisions, 4 Nov 2026 (second message, with an addendum; design session; the author's approvals)

Recorded verbatim. Dev only; the rule book is not locked; no threshold changed.

> Design session decisions (the author approved):
> - OQ-100: option 1. "Holds" = the undriven hum outlasts A6's slow threshold timescale on average (98% good / 90% clearly not); 129 tails per condition, pass if at most 7 go out. Do not lock yet: Sage is improved in dev first (see below).
> - OQ-101: accept all your suggestions (98% intervals per half; declared ±5% margin for "settles"; evenness vs the 99.5% upper value under random firing; two stable states only if the same split shows at 2+ stops). For the per-point "same state from every start" check: pass if the share of flagged points is no more than chance predicts (state the exact rule and its luck-fail rate).
> - OQ-99: yes, your recommended option (re-run the bursts with regions recorded, ~30 worker-minutes).
>
> Next for 2a (dev only, nothing locked, no thresholds changed):
> - Diagnose why a hum collapses late in a tail (the 1-in-25 failures that drop to zero). What happens just before the collapse?
> - Give 2-3 suggestions to raise the hold rate to ~98%+ using only whitelisted mechanisms or their declared settings, each with cost. Flag any suggestion that would need a new mechanism; those need the author's approval and must not make the hum trivially immortal.
>
> The author's idea to CHECK (not build): uneven density as a rescue. Dense spots in the web can amplify a weak last spark and relight a dying hum; where the spark lands is chance.
> - How uneven is point/thread density in the current layout already? Map it.
> - In the saved tails, do dying hums that recover pass through denser areas, and do collapses happen when the last activity is in sparse areas?
> - Does A6 flatten the advantage of dense spots (it raises thresholds of busy points)?
> - Would deliberately uneven density clash with the evenness rule (regions within 1.25x)? Would it need a whitelist change?
> - Give 2-3 suggestions. Report only; no changes without approval.
>
> Stage 3 definitions (from the design session, add to STAGE3_SPEC_DRAFT):
> - Damage ladder: healthy -> distress (low energy) -> damage (a point dies permanently) -> death (Sage can no longer respond; never reloaded). Damage is switched on in Stage 3.
> - Four-phase test: Sage (1) lives clearly longer (~2x) than the same Sage with learning off, (2) beats a random mover, (3) improves with experience, (4) recovers when conditions get harder.
> - Mirror the inner regions so the two outputs are equal (trial layout had output_R 117 points vs output_L 219).
> - Note for later: growth and thread good/bad marks may reshape dense/sparse areas over time (the author's idea).
>
> Report back short, in plain language.
>
> ADDENDUM (the author's decisions, read after the previous prompt):
> - Standing rule: any evenness or uniformity requirement is an authored choice and must go through the author. Unevenness may be where interesting behaviour comes from. If any rule clashes with this, flag it to the design session; do not decide.
> - The evenness parts of the 2a rule book (regions within 1.25x; spread no wider than random; and OQ-101's evenness fix) are ON HOLD, pending the author's decision. Do not lock them.
> - Design session suggestion (not decided): replace them with (a) unevenness reported, not judged, and (b) only an anti-cheat guard: no silent region, and the hum must not be carried by a tiny self-sustaining loop of a few points. Check this and give your own 2-3 options, each saying what cheat or failure it protects against.
> - Death is final: once a tail is fully silent, nothing may revive it. The author's dense-spot idea is about rescuing a dying hum before silence, never reviving.
> - Note: A6 flattening dense spots is welcome (it stops a dense spot trapping activity in a runaway loop). Report how much it flattens them in the density check.
>
> Report back short, in plain language.

**Standing rule from the addendum** (applies to every stage): any evenness or uniformity requirement is an authored choice and goes through the author. If a rule clashes with this, it is flagged to the design session, not decided.

**What was done (4 Nov 2026):**
- **Report:** `reports/STAGE2A_COLLAPSE_2026-11-04.md`.
- **Replays:** 22 saved tails were replayed exactly, with every firing recorded (all matched their saved results). There were also 6 runs with A6's threshold changes switched off, to measure how much A6 flattens dense spots. This was 15.8 minutes on 3 workers, under the 20-minute limit, so I ran it myself. Scripts: `scripts/stage2a_collapse_2026_11_04.py` and `scripts/stage2a_collapse_analysis_2026_11_04.py`.
- **OQ-99** built, tested and smoke-run: `scripts/stage2a_bursts_regions_2026_11_04.py`. The author starts it.
- **OQ-100 and OQ-101:** written into `STAGE2A_RULEBOOK_DRAFT.md` as decided, not locked. The evenness parts (P1d and OQ-101's evenness fix) are marked ON HOLD.
- **Raised:**
  - OQ-102: raising the hold rate;
  - OQ-103: the evenness replacement and anti-cheat guard;
  - OQ-104: the dense-spot idea;
  - OQ-105: evenness choices already built in, flagged to the design session.
- **Stage 3:** the definitions were added to `STAGE3_SPEC_DRAFT.md` on branch `stage3` only.

## 15. Decisions, 5 Nov 2026 (design session; the author's approvals)

Recorded verbatim. Dev only; the rule book is not locked; no threshold changed.

> Design session decisions (the author approved):
> - OQ-102: yes, test A6 targets 0.45 and 0.50 in dev (2,000 points first). Also, in dev the same evening, test B1 calming points switched ON (B1 is already built, not new; it matches the author's brakes idea of breaking up in-step waves). Give 2-3 suggestions for B1 settings, staying within its declared settings. Report lifetimes with honest intervals (current lifetime estimates rest on very few deaths; say so). Check "not saturated" at each setting.
> - Any setting chosen in dev is declared before any counted run; counted runs use seeds 1-3.
> - Anti-cheat guard (OQ-103/105): no region ever silent + at least half of points take part in a held hum's last 500 bins. "Half" is noted as an authored number. Unevenness reported, not judged.
> - Built-in evenness (same A6 target for every point; uniform scattering): keep for 2a, revisit in Stage 3. Record this as the author's decision.
> - Save every tail's per-point firings (~1 MB/tail) so the dense-spot rescue idea can be tested on many more troughs later.
> - Stage 3: outputs exactly equal (mirrored) on every layout.
>
> Nothing locked yet. Report back short, in plain language.

**The author's decision, recorded:** A6's single target for every point and the uniform scattering of points stay as they are for Stage 2a; both are revisited in Stage 3.

**What was done (5 Nov 2026):**
- **The hold-rate runs (OQ-102), built, not run:** `scripts/stage2a_holdrate_2026_11_05.py`, tests `tests/test_stage2a_holdrate.py`, smoke-run at tiny lengths. The author starts it: `python scripts/stage2a_holdrate_2026_11_05.py run`.
  - 2,000 points, seed 0, G = 2.0, B2 base, A6 at real speed (2 τ_θ). Each setting gets 50 tails: 5 stops × offsets 0, 100, …, 900 bins.
  - Settings:
    - A6 target 0.45 and 0.50 (new runs);
    - B1 on at its declared base numbers (the 29 Oct B1 + B2 run, target 0.40, reused);
    - B1 with the calming lasting 2 rest periods;
    - B1 with raise 1.0 (both declared "doubles", OQ-106);
    - the base itself, target 0.40, B1 off: 25 more tails (offsets 500–900), so it too has 50.
  - Checks first: one saved tail from each reused run is re-run and must match exactly.
  - Per setting: lifetime (constant-risk estimate, exact interval), share of tails that hold (exact interval), saturation in the settled run and in the busiest held tail (0.8 × ceiling, Stage 1 §15 D3), and the anti-cheat guard on every held tail.
  - About 16 worker-hours, about 6 hours on 3 workers. The targets and B1 at its base numbers come first (about 3 hours). Ctrl+C stops safely; the same command resumes.
- **Honest intervals:** the existing estimates rest on 1, 7 and 22 deaths. With 50 tails and no death, the 95% lower bound on the lifetime is only about 27,000 bins, while 0.98 per tail needs about 99,000. So this screen can show a clear gain or loss, not confirm 0.98; that is the locked test's job (129 tails per condition).
- **Every tail's firings are saved** (point and bin, about 1 MB per tail), with each point's firings in the driven bins before it. The rule book draft (§3) now says the same for the locked test.
- **The anti-cheat guard** is written into the rule book draft as P1d (not locked), with "half" marked as an authored number.
- **Stage 3:** "exactly equal (mirrored) on every layout" is recorded on branch `stage3` (`STAGE3_SPEC_DRAFT.md` §3.2).
- **Raised:** OQ-106, which B1 settings (all three suggestions are in the run, the base numbers first).
- **OQ-99 run done 5 Nov** (the author): `reports/STAGE2A_BURSTS_REGIONS_2026-11-05.md`. It reproduced 2 Nov bit for bit. No region shows a lasting response; one isolated window (output_R, 5 pokes, bins 90–99) is about what luck gives once in 10. Every region fires at 0.394–0.397 per point per time unit. Report-only; nothing changed.

## 16. Decisions, 5 Nov 2026 (the author, in chat)

Recorded verbatim.

> Run all three B1 settings. Don't mirror the wiring; balance which side food appears on instead.

What follows:
- **OQ-106:** all three B1 settings are tested: the base numbers, calming lasting 2 rest periods, and raise 1.0. The hold-rate script already runs all three with its default command (`python scripts/stage2a_holdrate_2026_11_05.py run`), so no code changed.
- **Stage 3** (branch `stage3` only, `STAGE3_SPEC_DRAFT.md` §3.2–§3.3):
  - the wiring is not mirrored;
  - the world balances which side food appears on, with suggestions for how;
  - the side-switch option for the four-phase test is flagged as clashing with this.
- **Hold-rate run done 5 Nov** (the author): `reports/STAGE2A_HOLDRATE_2026-11-05.md`. Both checks matched exactly. Targets 0.45 and 0.50, B1 base and B1 raise 1.0 held in 50/50 tails. The base and B1 with calming lasting 2 rest periods held in 48/50. This is within luck, so no setting is shown to reach 98%. Nothing is saturated, and the guard passes. B1 lowers activity and pins points at the floor. OQ-107 raised. Nothing changed.

## 17. Decisions, 5 Nov 2026, evening (design session; the author's approvals)

Recorded verbatim.

> Design session decisions (the author approved):
> - OQ-107: option 1. 200 tails each of target 0.45 vs 0.40, from new snapshots so tails cover more threshold states. Report honest intervals and the effective number of independent states.
> - B1 as built: dropped (no gain, lowers activity). The author's own brakes idea (tired points trigger nearby calming points) is a different trigger, untested, kept for later. Record it as such.
> - Explain the quick 22-bin death at target 0.40 in the report (diagnostic only).
>
> Stage 3 draft (stage3 branch only):
> - Food sides: option 1 (equal left/right counts per block, random order within each block).
> - Recovery phase: make food rarer at a declared time; side-switching not used.
> - The author's equilibrium idea (body and brain keep each other alive; fatigue is the balance shifting): in the draft, firing and moving cost energy, food restores it. Do NOT build a sleep or rest mechanism; report whether a resting state emerges on its own. Give 2-3 suggestions for how energy cost scales with activity, each with what could go wrong.
>
> Report back short, in plain language.

What follows:
- **OQ-107, option 1: the 200-tail screen** (`scripts/stage2a_holdscreen_2026_11_05.py`, `tests/test_stage2a_holdscreen.py`; the author starts it, about 2.5–3 hours on 3 workers).
  - Each setting's A6 run is continued from its last stop with pokes and A6 on. It saves 5 new snapshots at the run's own spacing (16,795 bins), as OQ-107 option 1 proposed.
  - Each new snapshot gets 30 tails (starting 0, 100, …, 2,900 bins after it), so each setting has 200 tails from 10 snapshots.
  - Checks first: one saved tail of each setting is re-run and must match exactly.
  - **Declared before the run:**
    - intervals treating the tails as independent;
    - the effective number of independent states, from how alike the tails of one snapshot are. The measure is each tail's trough: the fewest distinct points firing in any 10-bin stretch. It uses a one-way ICC and design effect, with the 10 snapshots as the floor;
    - the intervals again with the counts scaled to that number;
    - Fisher's exact test on tails, and an exact permutation test with snapshots as the units;
    - report-only: the troughs compared between the settings;
    - saturation and the anti-cheat guard as on 5 Nov.
- **B1 as built: dropped** from the Stage 2a dev candidates. The code stays, switched off. **The author's brakes idea** is recorded separately, as a different trigger, untested and kept for later: tired points trigger nearby calming points. B1's calming is triggered whenever a calming point fires, not by tiredness. Nothing is built for it.
- **The 22-bin death:** explained in `reports/STAGE2A_HOLDRATE_2026-11-05.md` §"The quick death", from an exact replay and the same stop with the pokes stopping 5–40 bins earlier or later (`scripts/stage2a_quickdeath_2026_11_05.py`, diagnostic only).
- **Stage 3** (branch `stage3`, `STAGE3_SPEC_DRAFT.md`):
  - food side by equal counts per block, in random order (§3.3);
  - recovery by rarer food at a declared time, with no side switch (§3.11);
  - energy: firing and moving cost, food restores, no rest mechanism built. Three cost suggestions, each with what could go wrong (§3.14).

**Result (6 Nov 2026):** `reports/STAGE2A_HOLDSCREEN_2026-11-06.md`.
- Target 0.45 held 199 of 200 tails (per tail 99.5%, 95% interval 97.2–99.99%); the base held 178 of 200 (89%, 84–93%).
- 0.45 is better with snapshots as units (p = 0.0006).
- Effective independent states: 200 each.
- Not saturated; the guard passes.
- 98% is not yet shown for 0.45. OQ-108 raised.

## 18. Decisions, 6 Nov 2026 (design session; the author's approvals)

Recorded verbatim.

> Design session decisions (the author approved):
> - OQ-108: option 1 (target 0.45 into the rule book draft, not locked). Before the lock: option 2 (prove 98% at 2,000 points) AND option 3 (0.45 at 5,000 points). Build ONE combined night script running option 2 first, then option 3, resumable, with the exact-match check first. The author starts it tonight.
>
> Stage 3 draft decisions (approved):
> 1. Energy with a lower limit on set-point drift.
> 2. Fixed energy cost per declared action.
> 3. A6 option (a): keep A6, report quiet spells; don't build rest in.
> 4. Firing cost scaled by (all points / living points), so damage never saves energy.
> 5. Food sides in blocks of 10, measured windows hold whole blocks.
>
> NEW, approved in principle — give 2-3 options for each:
> - Energy RESERVE (the author's idea, like the body's stored fat): active energy + a reserve; hunger = drawing on the reserve. This clashes with decision 1 / L1's single variable: show how to combine them and what whitelist change it needs. The author confirms after.
>
> Ideas to RECORD (not decided, for later in Stage 3):
> - Tiredness shadow: working hard builds a slow fatigue debt that raises energy costs; food does not clear it, only low activity (rest) does, so Sage can learn rest as a second, different fix. Note the clash with A6 (it pushes activity back up). Give 2-3 options for how it could fit.
> - Growth fed by food and rest (like protein building cells, repair during sleep): link to the growth step.
>
> Report back short, in plain language.

What follows:
- **OQ-108, option 1:** target 0.45 is in the rule book draft (`STAGE2A_RULEBOOK_DRAFT.md` §2), not locked.
- **Before the lock, options 2 and 3:** one night script, `scripts/stage2a_night_2026_11_06.py` (`tests/test_stage2a_night_1106.py`). The author starts it; about 8 hours on 3 workers.
  - **Checks first:**
    - the 5 Nov target-0.45 tail at stop 5, +900 is re-run at 2,000 points;
    - the 2 Nov 5,000-point tail at stop 1, +0 is re-run with the script's 5,000-point engine.
    - Both must match exactly.
  - **Option 2 first:** 240 more target-0.45 tails at 2,000 points, 24 per snapshot of the 200-tail screen, at starts not used yet.
    - **My reading of "prove 98%", declared in the script before the run:** a fixed size with one verdict at the end, so stopping early cannot help the result. Over all 440 tails, 98% per tail is proven if the lower end of the 95% lifetime interval (counts scaled to the effective states, as in the screen) is at least 98,997 bins.
    - The 5 Nov report's table (76, 158 or 234 more tails, depending on how many go out) was a sequential plan. 240 covers its largest case.
  - **Option 3 next** (it starts once no option-2 tail is waiting): target 0.45 at 5,000 points, seed 0. One A6 run to 2 τ_θ, then 50 tails (5 stops × starts 0–900), with saturation, the guard, settling and troughs reported.
    - The 2 Nov 5,000-point target-0.40 tails (24 of 25 held) are shown alongside.
    - 50 tails can show only "at least about 93%" if all hold: a check that the gain carries over, not a proof of 98%.
- **Stage 3** (branch `stage3`, `STAGE3_SPEC_DRAFT.md`):
  - decisions 1–5 recorded (§1, §3.3, §3.7, §3.14, §3.15);
  - the energy reserve: 3 options, with how each fits decision 1 and L1, and the whitelist change options 2–3 would need (§3.16);
  - the tiredness shadow recorded with 3 ways it could fit and the A6 clash (§3.17);
  - growth fed by food and rest recorded and linked to the growth step (§3.9, §3.18).

**Result (night of 6 Nov):** `reports/STAGE2A_NIGHT_2026-11-06.md`.
- Both checks matched exactly.
- **2,000 points:** target 0.45 held 439 of 440 tails (all 240 new ones). The declared verdict is **98% not proven**: low points differ slightly between snapshots (ICC 0.032), so the 440 tails count as about 178, and the lifetime lower bound is 79,200 bins against 98,997. Treating tails as independent, the range would be 98.7–99.99%.
- **5,000 points:** 49 of 50 held (98%, range 89–99.9%); settled at the target; not saturated; the guard passes.
- OQ-109 raised.

## 19. Decision, 6 Nov 2026 (design session; the author's approval)

Recorded verbatim.

> Design session decision (the author approved): OQ-109 option 1. Build the run: 10 new snapshots at 2,000 points, target 0.45, 30 tails each, exact-match check first, resumable. Apply the declared rule exactly; adjust nothing afterwards. If 98% is proven, prepare the lock (show the lock commit and the 3-4 night plan) but do NOT start the main run: The author pauses for [another project] after the lock. Report back short, in plain language.

What follows:
- **The run:** `scripts/stage2a_proof98_2026_11_06.py` (`tests/test_stage2a_proof98.py`). The author starts it; about 2.5–3 hours on 3 workers.
  - **Checks first:**
    - the screen's target-0.45 tail at snapshot 10, +2,900 is re-run and must match exactly;
    - the continuation must start exactly at snapshot 10 (bin 251,925).
  - **New:** snapshots 11–20, at the run's own spacing, with 30 tails each (starts 0–2,900).
- **The verdict:** the night's declared rule, applied to all 740 tails from 20 snapshots, with nothing adjusted afterwards. 98% is proven if the lower end of the 95% lifetime interval, with effective states, is at least 98,997 bins.
- **If proven:** I prepare the lock (the lock commit and the 3–4 night plan). The main run is not started; the author pauses for [another project] after the lock.
- **Still open before any lock** (`STAGE2A_RULEBOOK_DRAFT.md`):
  - A6's numbers (OQ-78) and OQ-79;
  - T_return (§6);
  - the starts, the run length, the A6-off comparison and the swing spread (§7).
  - These are needed to write the lock and to cost the night plan.

**Result (6 Nov):** `reports/STAGE2A_PROOF98_2026-11-06.md`.
- Both checks matched exactly.
- **98% per tail is proven by the declared rule:**
  - 738 of 740 tails held; 1 of the 300 new ones went out (slow fade);
  - the lifetime lower end is 116,219 bins against 98,997 needed (at least 98.3% per tail).
- The snapshot effect is real but small (ICC 0.037), and the rule allows for it.
- Not saturated; the guard passes.
- **The lock is prepared, not made:** OQ-110 (the choices still open, and a cost of about 8–9 nights rather than 3–4). The main run is not started.


## 20. Decisions, 7 Nov 2026 (design session; the author's approval)

Recorded verbatim.

> Design session decisions (the author approved):
> - B2 joins the whitelist with A6; update the spec line "exactly ONE new whitelist item".
> - For the other OQ-110 choices: list each in ONE plain line (choice + recommended answer + why) for a quick check. Do not lock until approved.
> - Main-run plan NOT decided yet. 8-9 nights is too long (Stage 3 and a 3-4 day [another project] pause still to fit). Check these ideas and add your own; give cost, what it changes about a PASS, and risks for each:
>   1. Sequential testing: tails in declared batches, stop once the verdict is clear (declared before the lock).
>   2. Speed up the code (profiling, numba/compiled hot loops), proven bit-identical against saved runs.
>   3. Free cloud compute (Kaggle/Colab, private notebooks) running some conditions in parallel with the laptop, even during [another project] days; every result must match an exact-replay check. No personal info leaves the repo.
>   4. 10,000 points as a declared follow-up during Stage 3, with the 2a verdict resting on 2,000 + 5,000.
>   Also: can any of these be combined safely? Give the shortest honest plan.
> - Measure the 10,000-point speed (<20 min) only when the laptop is free, not alongside [another project].
> - Your estimates have run low; add a safety margin to every estimate.
>
> Report back short, in plain language.

What follows:
- **B2 joins the whitelist with A6** (§1 and §2 updated).
  - My reading: B2 is on the same footing as A6. It takes effect at the lock, at numbers approved then (proposed: use 0.5, recovery 3 rest periods). Until then it stays dev-only, and no code guard changes.
- **The other OQ-110 choices**, one line each: `reports/STAGE2A_PLAN_OPTIONS_2026-11-07.md` §1. Nothing is locked.
- **The main-run plan options:** the same report, §2–§4. Not decided.
- **The 10,000-point speed** was measured with the laptop free: `scripts/stage2a_speed_2026_11_07.py`, under 20 minutes.

## 21. Decisions, 7 Nov 2026 (design session and the author)

Recorded verbatim.

> Design session decisions (the author approved):
> - Plan: batched hold test (declared looks, early stop) + 2a verdict on 2,000 and 5,000 points; 10,000 points is a declared follow-up during Stage 3.
> - OQ-110 choices 1-5 and 7-11: accept your recommendations.
> - Choice 6 (starts): keep 3 starting strengths at 2,000 points (so "same state from every start" stays testable), 1 at 5,000. Give the added cost.
> - No 4th worker (laptop cooling limits).
> - Cloud compute: not used.
> - Now: write the lock commit, build the main-run script with tests and a short non-counting trial. Show me the lock commit before the author starts anything. The main run starts only after the [another project] pause.
> Report back short, in plain language.

**The author's answers in chat, the same day:**
1. **Starts:**
   - at 2,000 points, G = 1.00 / 1.45 / 2.00;
   - at 5,000 points, G = 2.00.
2. **Hold tails:** 43 stops, up to 4 tails each.
   - Batch 1: +0 at every stop.
   - Batch 2: +100 at every stop.
   - Batch 3: +200 at every stop, and +300 at 21 alternate stops.
   - Looks after 43, 86 and 150 tails.
3. **Re-derived by the declared principles:**
   - P2's band level is 98.1% (24 curves);
   - P3c passes if at most 126 of 2,000 points are flagged (9 comparisons). A point is flagged if the two starts' mean θ_i/G over the 5 burst stops differ by more than t(0.975, 8) × √((s₁² + s₂²)/5).
4. **The plan rules:**
   - the 5,000-point leg is skipped if the verdict is already FAIL after 2,000 points;
   - the 10,000-point follow-up uses the same locked rules (1 start, G 2.0, 3 layouts, batched), and its result is reported beside the 2a verdict without changing it.
5. **Before the lock, a short dev check** of G 1.00 and 1.45 at target 0.45 on seed 0, with the cost given first. The author chose option A: settling runs plus 25 tails per G.
6. **Settling time is 2 τ_θ** (it replaces choice 7's 1.5 τ_θ), and the check runs at 2 τ_θ.
   - Why: the 5 Nov G 2.0 target-0.45 run, cut at 1.5 τ_θ, fails the settling rule (rate 0.947 of target, drift 6.4% per τ_θ). At 2 τ_θ it passes (0.975, 2.9%).
   - My earlier reason for 1.5 τ_θ ("settled within about 0.3 τ_θ") was wrong.

**The start check:** `scripts/stage2a_startcheck_2026_11_07.py` (`tests/test_stage2a_startcheck.py`). The author starts it; about 2.2 hours, 3.3 with the margin.
- An exact-match check runs first.
- Then 2 τ_θ runs at G 1.00 and 1.45, with snapshots at the planned 5 burst stops, and 25 tails per G.
- The planned P1a, P1b-style holds, saturation, the guard, P4 and a P3c preview are declared in the script before the run.
- The lock waits for its result. Nothing is locked yet.

**Added cost of 3 starts at 2,000 points** (with the ×1.5 margin, at 2 τ_θ):
- about 45 worker-hours expected, 72 at worst;
- about 15–24 hours on 3 workers.

**The whole main run (2,000 + 5,000 points, batched):**
- about 170 worker-hours expected and 235 at worst;
- about 57–78 hours on 3 workers, or 6–8 nights.
- Of that, about 6 hours on 3 workers comes from 2 τ_θ instead of 1.5.

**Result (start check, 7 Nov):** `reports/STAGE2A_STARTCHECK_2026-11-07.md`.
- The check matched exactly.
- All 50 tails held (25 at G 1.00, 25 at G 1.45); not saturated; the guard passes.
- **Neither low start settles within 2 τ_θ:**
  - G 1.00: rate 0.85, drift 17% per τ_θ;
  - G 1.45: 0.94 and 6.8%.
- **The cause is delay:** all three starts head to the same thresholds at the same speed. G 1.00 barely fires for about half a τ_θ.
- The P3c preview is over its limit for every pair, and 4% of points touched the floor at G 1.00.
- OQ-111 raised. Nothing is locked.

## 22. Decision, 7 Nov 2026 (the author): OQ-111

Recorded verbatim.

> OQ-111 option 1, but give the cost of 3.5 τ_θ as a safety margin against slower layouts. State openly in the rule book that this was decided after the start check.

**My reading:**
- Option 1 holds: the three far-apart starts stay (G 1.00 / 1.45 / 2.00 at 2,000 points), and P4 is counted over the settled half only. 5,000 points stays at 2 τ_θ.
- **The run length at 2,000 points is 3 τ_θ or 3.5 τ_θ.** That waits for the author's choice (OQ-112), because the lock needs the exact number.
- The rule book draft now says openly that both changes were made after the start check (`STAGE2A_RULEBOOK_DRAFT.md`, history and §3, §4). The locked rule book will carry the same text.

- **Cost model:** the same as for the plan. At 2,000 points the planning speed is 50 ms per bin under a 3-worker load, and 1 τ_θ is 83,975 bins (about 1.17 hours per run). There are 9 settling runs at 2,000 points (3 layouts × 3 starts), 3 rounds on 3 workers. Hold tails, bursts and frozen tests are unchanged. 5,000 points stays at 2 τ_θ. ×1.5 margin included.
- **Added cost over the decided 2 τ_θ:**

  | Run length at 2,000 points | Worker-hours | On 3 workers | Whole main run on 3 workers |
  |---|---|---|---|
  | 2 τ_θ (as decided) | — | — | 57–78 h (about 6–8 nights) |
  | **3 τ_θ** (option 1) | +16 | **+5.3 h** | 62–83 h (about 6–8 nights) |
  | **3.5 τ_θ** | +24 | **+7.9 h** (2.6 h more than 3 τ_θ) | 65–86 h (about 7–9 nights) |
  | 4 τ_θ | +32 | +10.5 h | 68–89 h (about 7–9 nights) |

- **Measured:** the start check's two 2 τ_θ runs took 1.34 and 1.36 hours (about 29 ms per bin), faster than the 50 ms planning speed. The quiet start at G 1.00 may run faster than settled firing, so the planning speed is kept.
- **What the margin buys (rough):** P1a is judged over the second half of the run. Extending the run by 0.5 τ_θ moves the start of that half by only 0.25 τ_θ. So 3.5 τ_θ covers a layout that lights up about 0.25 τ_θ later than seed 0 does at G 1.00 (about 0.95 instead of 0.7 τ_θ, roughly a third slower); 4 τ_θ covers about 0.5 τ_θ later. This is a reading of one layout's fitted curve, not a measurement.

Nothing is locked. The lock commit follows OQ-112.

## 23. Decision and the lock, 7 Nov 2026 (the author): OQ-112

Recorded verbatim.

> OQ-112: 3.5 τ_θ. Write the lock commit.

**Done in the lock commit:**
- **The rule book:** `STAGE2A_RULEBOOK_DRAFT.md` became **`STAGE2A_RULEBOOK.md`, marked LOCKED**, with every value filled in. The run length at 2,000 points is 3.5 τ_θ (293,913 bins); at 5,000 points it is 2 τ_θ (227,908 bins). The three decisions made after seeing dev data are stated in its §11.
- **The whitelist (§2):** A6 and B2 are on it, at the locked numbers.
- **The guards (§5):**
  - `runner._A6_AWAITING_APPROVAL = False`;
  - a run that is not a dev run must use exactly the locked A6 and B2 numbers (`sage/stage2a_lock.py`);
  - B1 stays dev-only.
  - Tests updated.
- **Details first fixed at the lock** (each follows the dev code or the decided plan; listed for the design session's check before any counted run):
  1. the +300 tails of batch 3 sit at the 21 even-numbered hold stops (2, 4, …, 42);
  2. the burst moments are 20 per burst stop, at 0, 100, …, 1,900 bins after it. The burst generator's seed is (20261107, layout seed, size, round(100 × G), burst stop, moment);
  3. P2's two halves are alternate moments in time order (50 bursts each), with intervals t(98.1%, 49);
  4. the frozen tests run at burst stops 1 and 5 (hold stops 9 and 43). Their rhythm start comes from plain Stage 1 at G 3.0 after 300 bins on the same layout, as in the dev bistability test;
  5. P1c is checked over the settled half and over every held tail;
  6. P1d's driven check covers the 500 driven bins before each hold stop;
  7. the verdict's order of reading: a condition fails on a layout if it fails for any start there.
- **Not started:** the main-run script, its tests and the short trial come next. Nothing runs until the design session has seen the lock commit and the [another project] pause has begun; the author starts it.

## 24. The lock approved; the main-run script, 7 Nov 2026

Recorded verbatim.

> Lock approved, including the 7 details. Build the main-run script and trial.

**Built:** `scripts/stage2a_main_2026_11_07.py` (`tests/test_stage2a_main.py`, 15 tests).
- **What it runs:** exactly the rule book: the exact-match checks first, then the runs, batched hold tails, bursts and frozen tests. Then the 5,000-point leg, only after a complete 2,000-point leg that is not FAIL. The verdict comes last (`verdict.json`, `VERDICT.md`).
- **Every number is the rule book's,** and the tests check each one against it. They also check the batched test's luck rates exactly (4.1% and 0.32%).
- **How the evaluator reads the verdict (§6):** the pass conditions are P1–P4. A part failing (for example P1b) fails that condition for its start, and a condition fails on a layout if it fails for any start there.
- **Run conditions:** a counted run refuses a dirty tree, and refuses to resume under a different commit.
- **The trial:** `python scripts/stage2a_main_2026_11_07.py trial`. Seed 0, dev runs, never counted. Every job type runs through the same code, with shortened lengths:
  - runs of 4,000 bins;
  - tails of 100 bins after offsets of 0 / 10 / 20 / 30 bins;
  - 2 burst moments per stop;
  - frozen tests of 300 bins.

  It always runs the 5,000-point leg.

**Result (trial, 7 Nov):** `reports/STAGE2A_MAIN_TRIAL_2026-11-07.md`. Every job type ran end to end with no errors in 45 minutes; every check matched; the trial verdict FAIL is expected for 4,000-bin runs and never counts. Disk: the counted run writes about 4–6 GB, against 12 GB free on C:.

**Result (counted main run, 8 Nov): FAIL.** `reports/STAGE2A_MAIN_RUN_2026-11-08.md`; `runs/stage2a_main/VERDICT.md`, commit `4780886`, clean tree. P3c (the same state from every start) failed on all 3 layouts at 2,000 points (flagged points per pair 126–392 against a limit of 126; 8 of 9 pairs over), so P3 fails on every layout (rule book §6). P1, P2 and P4 passed in all 9 runs; all 387 hold tails held. The 5,000-point leg was skipped by rule. "G 1.00 had not finished settling" is recorded as a reading, not a result. No rule or verdict changed.

**Result (P3c follow-up, 17 Nov): FAIL.** `reports/STAGE2A_FOLLOWUP_RUN_2026-11-17.md`; rule book `STAGE2A_FOLLOWUP_RULEBOOK.md` (LOCKED 16 Nov, commit `33a5d4e`), labelled "designed after the 2a FAIL; 2a stays FAIL".
- P3c failed on all 3 layouts (20–22). On every layout G 1.00 vs G 2.00 flagged 252–266 points against limits of 179–191 (1.25 × the layout's largest twin-pair count); 6 of 9 start pairs passed.
- Luck rate re-estimated from the run's own twins: 0.8%, reported only.
- Readings, not results: the twin floor is unchanged at about 0.37%; G 1.00 was still converging; a small lasting memory of the start is not ruled out; network-wide averages are identical across starts.

## Stage 2a CLOSED — 18 Nov 2026 (the author)

Stage 2a is closed. **There will be no further 2a tests.** Its official verdict stays **FAIL** (counted main run, 8 Nov). The P3c follow-up (FAIL, 17 Nov) is reported beside it, never instead of it.

**Note for Stage 3:** gentle starts settle slowly. After 5 τ_θ, G 1.00's threshold drift was still about 2–4 times that of the G 1.45 start (3.5–5 times G 2.00), and its gap to the other starts was still closing. A Stage 3 life that begins from a gentle state may need longer to settle before anything is measured.
