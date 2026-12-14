# HANDOFF.md — Project Sage, Stage 1

Written 20 October 2026 for a fresh Claude Code session. It replaces every earlier handoff. **CLAUDE.md always wins over this file.** Read CLAUDE.md in full, including §13 to §15.4, then `PREREGISTRATION.md` and `OPEN_QUESTIONS.md`.

---

## Stage 2a — CLOSED 18 November 2026 (the author)

- **Stage 2a is closed. There will be no further 2a tests.** Its official verdict stays **FAIL** (counted main run, 8 Nov, `reports/STAGE2A_MAIN_RUN_2026-11-08.md`).
- **P3c follow-up: FAIL** (17 Nov, `reports/STAGE2A_FOLLOWUP_RUN_2026-11-17.md`; rule book `STAGE2A_FOLLOWUP_RULEBOOK.md`, LOCKED 16 Nov, commit `33a5d4e`). It is labelled "designed after the 2a FAIL; 2a stays FAIL" and reported beside 2a.
  - G 1.00 vs 2.00 failed on all 3 layouts; 6 of 9 start pairs passed.
  - The luck rate, 0.8%, is reported only.
- **Note for Stage 3:** gentle starts settle slowly. After 5 τ_θ, G 1.00's drift was about 2–4 times that of the G 1.45 start (3.5–5 times G 2.00).
- **Kept for now (the author, 18 Nov):** the pinned copies `~/sage-followup` (3.5 GB, the follow-up's 15 runs) and `~/sage-calib` (0.7 GB, the 14 Nov twins). Both are detached git worktrees, so delete them only with the author's approval, using `git worktree remove`.

## Stage 2a — 28 October 2026 (history)

- **Branch `stage2`**; `master` is Stage 1 as it ended (`d1b4465`, official verdict **FAIL**, `reports/VERDICT.md`). Everything below this section is the Stage 1 handoff, kept as history.
- **Spec:** `STAGE2_SPEC.md` (the author's 28 Oct decisions verbatim, and A6 as built). **Proposal and dev results:** `reports/STAGE2A_PROPOSAL_2026-10-28.md`. **Rule book outline (draft, not locked):** `STAGE2A_RULEBOOK_DRAFT.md`. **Open:** OQ-74 to OQ-79 (`OPEN_QUESTIONS.md` §8b).
- **A6 (self-steadying) is built behind `homeostasis.enabled` (false in the baseline).** Off = Stage 1 bit for bit (`tests/test_homeostasis.py` against `tests/data/stage1_reference.npz`, recorded on `d1b4465`). Snapshot format 4. Until the author approves A6's numbers, `runner._A6_AWAITING_APPROVAL = True` refuses any run with A6 on that is not a non-reportable dev run.
- **Main dev finding (OQ-79):** at 2,000 points A6 reaches the target rate and the same thresholds from every start, but the settled state alternates between network-wide rhythm and silence; the tail dies or holds depending on when the pokes stop; no slow fade seen.
- **Tests:** 269 passing (`python -m pytest tests/ -q -p no:warnings`, about 3–4 min).
- **28 Oct, second message (`STAGE2_SPEC.md` §6):** OQ-74 to OQ-77 approved; OQ-78 (the numbers) not approved; OQ-79: the design session asked for a real-speed dev test first (`scripts/stage2a_realspeed_2026_10_28.py`); run 28 Oct with the author's go-ahead (117 minutes). Result (`reports/STAGE2A_REALSPEED_2026-10-28.md`): the alternation persists; frozen thresholds show two stable states (rhythm / silence) at most moments; tails die in silence and hold in rhythm.
- **28–29 Oct, third message (`STAGE2_SPEC.md` §7):** candidate mechanisms B1 (calming points) and B2 (tired threads) built as dev-only switches, off by default (off = Stage 1 bit for bit; `tests/test_mechanisms.py`). Sweep script `scripts/stage2a_b1b2_2026_10_29.py` (commands in its docstring), smoke-tested; **no sweep run yet** (OQ-84: about 4–6 h, needs the author's go-ahead).
- **29 Oct (`STAGE2_SPEC.md` §8):** OQ-80: calming points send no strike (as-built kept as `calming.strike_excites`); OQ-81 to OQ-83 approved; Part 1 approved, started by the author (`python scripts/stage2a_b1b2_2026_10_29.py part1`). Standing rules: overnight runs allowed; every decision raised carries 2–3 suggestions.
- **29 Oct, Part 1 read:** `reports/STAGE2A_B1B2_PART1_2026-10-29.md`. No two stable states at Stage 1 thresholds in any setting; B2 and B1 + B2 give a gradual ramp. Raised OQ-85 to OQ-87.
- **29 Oct, after Part 1 (`STAGE2_SPEC.md` §9):** OQ-85 option 1, OQ-86 option 3, OQ-87 wait. Built `tonight` (control, frozen re-test with B1 + B2, Part 3 with B1 + B2 and with B2, tails, frozen tests), started by the author: `python scripts/stage2a_b1b2_2026_10_29.py tonight`.
- **29 Oct night, done** (`reports/STAGE2A_B1B2_PART3_2026-10-29.md`): control exact; swing gone with B1 + B2 and with B2; no two stable states at any tested threshold set; all tails hold. OQ-88 to OQ-90 raised.
- **29 Oct, after Part 3 (`STAGE2_SPEC.md` §10):** OQ-88 option 1 (B2 alone), OQ-89 options 1 + 3 plus the group question, OQ-90 leave. Built the 30 Oct night, started by the author: `python scripts/stage2a_b2_2026_10_30.py night`.
- **30 Oct night done** (`reports/STAGE2A_B2_NIGHT_2026-10-30.md`): no two stable states anywhere with B2 alone; at target 0.4 the settled state holds only 5–10% of threshold above the edge; at target 0.2 it settles below it; the hum is the whole network, evenly. OQ-91 to OQ-93 raised.
- **30 Oct decisions (`STAGE2_SPEC.md` §11):** OQ-91 keep the B2 base numbers; OQ-93 accepted; OQ-92 work built for the second night, started by the author: `python scripts/stage2a_response_2026_10_30.py night`.
- **30 Oct second night done** (`reports/STAGE2A_RESPONSE_2026-10-30.md`): tails that hold, 0 / 3 / 18 / 24 of 25 at targets 0.25 / 0.30 / 0.35 / 0.40; the background is low and evenly spread; the network is chaotic (every effective poke changes which points fire everywhere, for good), while a burst's extra firings are back near zero within about 3–5 bins. OQ-94 to OQ-96 raised.
- **30 Oct decisions (`STAGE2_SPEC.md` §12):** OQ-95 target 0.40; OQ-96 the same per-point target, check at 5,000; OQ-94 200 bursts, "gone" fixed; the rule book direction. Built the 2 Nov night (`python scripts/stage2a_night_2026_11_02.py night`) and rewrote `STAGE2A_RULEBOOK_DRAFT.md` (DRAFT).
- **2 Nov night done** (`reports/STAGE2A_NIGHT_2026-11-02.md`): a poke's extra activity is a 3-bin peak and a 16-bin dip, net zero by bin 20; nothing lingers above about 4–5 per bin; the 5,000-point check matches 2,000 (24/25 tails hold, evenly spread). The background band was about √2 too narrow; fixed 4 Nov, summary rebuilt. The rule book draft has been updated (results, costs). OQ-97 and OQ-98 raised.
- **4 Nov (`STAGE2_SPEC.md` §13):** OQ-97 options 1 + 3, OQ-98 option 1. Luck-fail review of the rule book draft: `reports/STAGE2A_RULEBOOK_REVIEW_2026-11-04.md`. OQ-99 to OQ-101 raised. 2b is folded into Stage 3, which has a draft spec on branch `stage3` (worktree `~/sage-stage3`; no code).
- **4 Nov, second message (`STAGE2_SPEC.md` §14):** OQ-99, OQ-100 and OQ-101 answered (rule book updated, not locked). Evenness rules ON HOLD; standing rule: any evenness requirement goes through the author. Collapse and density report: `reports/STAGE2A_COLLAPSE_2026-11-04.md` (the hum is a wave cycle; a collapse is a trough with too few sparks; A6 flattens dense spots' firing rate but not their reach). OQ-99 script built (`scripts/stage2a_bursts_regions_2026_11_04.py run`, the author starts it). OQ-102 to OQ-105 raised. Stage 3 definitions added on `stage3`.
- **5 Nov (`STAGE2_SPEC.md` §15):** OQ-102 to OQ-105 answered. The hold-rate dev runs are built: A6 targets 0.45 / 0.50, B1 on at 3 declared settings, 25 more base tails; every tail saves its firings (`python scripts/stage2a_holdrate_2026_11_05.py run`, the author starts it, about 6 h). The anti-cheat guard is in the rule book draft (P1d). OQ-106 (B1 settings) raised. Stage 3: outputs exactly equal (mirrored), recorded on `stage3`.
- **5 Nov, OQ-99 run done:** `reports/STAGE2A_BURSTS_REGIONS_2026-11-05.md` (no region shows a lasting response; regions fire at the same rate).
- **5 Nov, hold-rate run done:** `reports/STAGE2A_HOLDRATE_2026-11-05.md`. Four settings held 50/50; the base and B1 with calming lasting 2 rest periods held 48/50. Within luck, so 98% is not shown. Not saturated; the guard passes. OQ-107 raised.
- **5 Nov, evening (`STAGE2_SPEC.md` §17):** OQ-107 option 1. The 200-tail screen is built (`python scripts/stage2a_holdscreen_2026_11_05.py run`, the author starts it, about 2.5–3 h). B1 as built dropped; the brakes idea is kept for later, untested. The 22-bin death is explained in the hold-rate report. Stage 3 draft: food sides, recovery and energy (on `stage3`).
- **6 Nov (`reports/STAGE2A_HOLDSCREEN_2026-11-06.md`):** 200-tail screen read. Target 0.45 held 199/200, the base 178/200; 0.45 better (p = 0.0006, snapshots as units); 200 effective states each; not saturated; guard passes; 98% not yet shown for 0.45. OQ-108 raised.
- **6 Nov, decisions (`STAGE2_SPEC.md` §18):** OQ-108 option 1: target 0.45 in the rule book draft (not locked). The combined night script is built (`python scripts/stage2a_night_2026_11_06.py run`, the author starts it, about 8 h): checks, then option 2 (240 more 2,000-point tails; proves 98% or not), then option 3 (0.45 at 5,000 points). Stage 3 draft: decisions 1–5, the energy reserve options, the tiredness shadow and growth ideas (on `stage3`).
- **Night of 6 Nov (`reports/STAGE2A_NIGHT_2026-11-06.md`):** checks matched. At 2,000 points 0.45 held 439/440, but 98% is not proven by the declared rule (snapshot effect, ICC 0.032; lower bound 79,200 against 98,997 bins). At 5,000 points it held 49/50, settled, not saturated, guard passes. OQ-109 raised.
- **6 Nov, OQ-109 option 1 (`STAGE2_SPEC.md` §19):** the proof run is built (`python scripts/stage2a_proof98_2026_11_06.py run`, the author starts it, about 2.5–3 h): 10 new snapshots × 30 tails; the declared verdict over all 740 tails. If proven: prepare the lock and the 3–4 night plan; do not start the main run (the author pauses for [another project]).
- **Proof run, 6 Nov (`reports/STAGE2A_PROOF98_2026-11-06.md`):** checks matched. 98% is proven by the declared rule: 738 of 740 held, lifetime lower end 116,219 against 98,997 bins. The snapshot effect is real, ICC 0.037, and allowed for. The run took about 5.8 h; my estimate had left out the driven bins before each tail. OQ-110 raised: the lock's open choices, and a cost of about 250 worker-hours, 8–9 nights, not 3–4.
- **7 Nov (`STAGE2_SPEC.md` §20):** B2 joins the whitelist with A6, effective at the lock. Options report `reports/STAGE2A_PLAN_OPTIONS_2026-11-07.md`: the OQ-110 choices one line each, and the plan ideas with costs (×1.5 margin). Shortest honest plan: 2,000 + 5,000 points, a batched hold test, 10,000 as a declared Stage 3 follow-up, about 4 nights (up to 5). 10,000-point speed measured (1.77 × 5,000).
- **7 Nov, second message (`STAGE2_SPEC.md` §21):** the plan and OQ-110 decided; settling is 2 τ_θ (the 1.5 τ_θ cut fails the settling rule even at G 2.0). The start check is built: `python scripts/stage2a_startcheck_2026_11_07.py run`, about 3.3 h with the margin.
- **Start check, 7 Nov (`reports/STAGE2A_STARTCHECK_2026-11-07.md`):** all 50 tails held, but G 1.00 and 1.45 do not settle within 2 τ_θ (they start late, then head to the same state). The planned run would very probably FAIL P1a, P3c and P4 for that reason. OQ-111 raised.
- **OQ-111 answered 7 Nov (`STAGE2_SPEC.md` §22):** option 1; stated openly in the rule book draft as decided after the start check. OQ-112 raised: 3 or 3.5 τ_θ at 2,000 points (+5.3 h or +7.9 h on 3 workers).
- **The lock, 7 Nov (`STAGE2_SPEC.md` §23):** OQ-112 = 3.5 τ_θ. `STAGE2A_RULEBOOK.md` is LOCKED (the draft file was renamed into it); A6 and B2 are on the whitelist; a run that is not a dev run must use the locked numbers (`sage/stage2a_lock.py`). Seven details first fixed at the lock are listed in §23 for the design session to check.
- **Lock approved (with the 7 details), 7 Nov (`STAGE2_SPEC.md` §24).** Main-run script built: `scripts/stage2a_main_2026_11_07.py` (`run` = counted, `trial` = seed 0 shortened, never counts; `verdict` rebuilds the verdict).
- **Trial done, 7 Nov (`reports/STAGE2A_MAIN_TRIAL_2026-11-07.md`):** every job type ran end to end, checks matched, 45 minutes; trial verdict FAIL as expected for 4,000-bin runs (never counts). Disk: 12 GB free on C:, the counted run writes about 4–6 GB.
- **Disk cleanup, 8 Nov (the author approved):** Stage 1's Phase C run folders were removed from C: after the copies were checked file by file (SHA-256, 3,589 files, 14,901,655,799 bytes). **Backups:** `<backup>\phaseC` (a full copy, same SSD as C:), `<backup>\phaseC.zip`. The 19 small files at the top of `runs/phaseC` were kept (frozen `reference_N*.json` and `passive_fade_N*.json`, topology files, `queue.json`, `verdict.json`, `VERDICT.md`, `dashboard.html`): the main-run script and its tests read `runs/phaseC/reference_N{2000,5000}.json`. Also done: `conda clean --all` and the two Android virtual phones deleted (not Sage-related). C: has 31.5 GB free.
- **Counted main run, 8 Nov: official verdict FAIL** (`reports/STAGE2A_MAIN_RUN_2026-11-08.md`, `runs/stage2a_main/VERDICT.md`, commit `4780886`). P3c failed on all 3 layouts at 2,000 points; P1, P2 and P4 passed everywhere; the 5,000-point leg was skipped by rule. The untracked `Claude outputs/` folder (a draft public README) was moved to `<notes>`, not committed.
- **14 Nov, the author approved option C, step 1 only:** the P3c calibration with same-start twins. It's a dev check that never counts; 2a stays FAIL.
  - Script `scripts/stage2a_calib_2026_11_14.py`, tests `tests/test_stage2a_calib.py`.
  - Layout 0, 2,000 points, locked A6 + B2, start G 1.45, 3.5 τ_θ with the 2a stops.
  - 3 twins that differ only in poke seed: 1,000,003 / 2,000,006 / 3,000,009.
  - It runs from its own pinned copy, `~/sage-calib` (a detached git worktree), with output in `runs/stage2a_calib/` there.
  - When it's done: propose the follow-up lock and build nothing else.
  - **Done 14 Nov, 17:37** (`reports/STAGE2A_P3C_CALIBRATION_2026-11-14.md`). Between twins, P3c flags 105–112 of 2,000 (about 5.4%; the 126 limit would pass). The twin gap is flat at about 0.37% per point. So chaos alone does not explain the 2a FAIL. The follow-up lock proposal (13 items, 3 P3c options, costs) is in the report; the author decides.
- **15 Nov:**
  - The P3c note in the 2a report was updated: the twins weaken "chaos alone".
  - The follow-up lock was drafted in `STAGE2A_FOLLOWUP_LOCK_DRAFT.md`; it was locked 16 Nov (next bullet). Setup: layouts 20–22, G 1.00/1.45/2.00, 5 τ_θ, 2 extra twins per layout.
  - Luck-fail (calibration report §7): option 1 without a margin fails by luck in 87% of follow-ups. With a margin of 1.25 × the largest twin-pair count, that drops to 2.8% (recommended, no extra cost).
  - The margin m is for the author to choose. The `sage-calib` copy is kept.
- **16 Nov: the follow-up is LOCKED by the author (lock commit `33a5d4e`).** It is `STAGE2A_FOLLOWUP_RULEBOOK.md`, labelled "designed after the 2a FAIL; 2a stays FAIL".
  - Margin: 1.25 × the layout's largest twin-pair count.
  - Script `scripts/stage2a_followup_2026_11_16.py`, tests `tests/test_stage2a_followup.py`.
  - Before the lock: a build check on layouts 20–22 (zero aborts) and a trial (seed 0, 3.4 min, never counts).
  - It runs from its own pinned copy, `~/sage-followup`. The author starts it; 15 runs, about 39 h with the margin.

## 0. In one paragraph

**Update, 20 October 2026 (CLAUDE.md §15.5):** OQ-72 was answered (readings (a)–(d) confirmed as built), the pre-registration is **APPROVED by the author** and frozen, the Phase C planning guard is released, and `master` is pushed to the private remote `origin` (<private backup repository>). Phase C has not started; the author starts it himself (§6). **Don't commit code while Phase C is queued or running.** Sections below marked as blocked by OQ-72 are history.

Stage 1 is built and tested. The pre-registration is complete and marked **FINAL DRAFT — awaiting the author's sign-off**, and the criteria evaluator is built. **The sign-off has not been recorded**, because building the evaluator showed that the decision table does not say which verdict wins when several outcome rows apply at once (**OQ-72**). The next step is to wait for the answer to OQ-72, then make the sign-off commit (§15.4 S4). **Phase C has not started.** the author starts it himself from his own PowerShell window (§6 below).

## 1. Roles and standing rules

- **The author** owns all design decisions and the theory. **The design session** (Claude, separate chat) owns mathematical soundness; its decisions arrive as pasted messages headed "PROJECT SAGE → Claude Code". **You** implement and make no design decisions.
- **Whitelist only** (CLAUDE.md §1a: A1–A5, with A3 amended by §15 D1). Nothing else may decide what the system does.
- **At any ambiguity, stop**: record it in `OPEN_QUESTIONS.md` §8a and raise it in chat. Don't adopt a provisional reading.
- **No tuning.** Criteria are never edited once Phase C results exist.
- **Jobs:** ask the author before any job over 20 minutes; run in daytime only, never overnight. He starts reportable queues himself.
- **Reproducibility:**
  - Reportable runs refuse to start on a dirty tree.
  - A queued run refuses to start if the code has moved since it was planned, so **never commit code changes while Phase C is queued or running**.
- **Reporting:** report failures plainly. Never call anything "working" or "critical" beyond what §7 of the pre-registration states.
- **Recording decisions:** record every answer in `OPEN_QUESTIONS.md` §10, and each decision set in CLAUDE.md as a new §15.x, verbatim.
- **Pronouns:** use they/them for the author (pronouns not stated).
- Keep `SAGE_ACADEMIC_PARALLELS.md` up to date, and never invent citations.
- When finishing a task, give a plain-words summary first, then what was done, what was tested, and any deviations.

## 2. Repository state

| | |
|---|---|
| Path | `~/sage`, branch `master`, **no remote yet** (S6 backup pending, due 25 Oct) |
| Last commit | this handoff, on top of `b2b9319` (criteria evaluator, N0 = 10,000 speed, OQ-72) |
| Tests | **241 passing**: `python -m pytest tests/ -q -p no:warnings` (about 5–9 min) |
| Commit identity | `git -c user.name="<author>" -c user.email="<author email>" commit ...`, message ending with the Co-Authored-By line the session gives |
| Machine | a 4-core Windows laptop. At most 3 parallel runs. Other heavy jobs running alongside roughly double all timings |
| Python | 3.12.10; numpy 2.4.1, scipy 1.18.1, numba 0.67.0, mrestimator 0.2.0, powerlaw 2.0.0 |

Practical notes:
- **Imports:** test helpers live in `tests/sage_testkit.py`. Never write `from tests.x import`, because a site-packages `tests` package shadows the repo's.
- **Multi-line edits:** write a Python script to the scratchpad with the Write tool, then run it. Bash heredocs containing backticks get mangled.
- **No magic numbers:** `tests/test_no_magic_numbers.py` rejects numeric literals in `sage/`. Use one named constant per line, or a config key with a `_SCHEMA` row citing its CLAUDE.md section.
- **Console output:** printing non-ASCII needs `PYTHONIOENCODING=utf-8`.

## 3. Amendments, in brief (full text in CLAUDE.md)

- **§13 (22 Sep):**
  - wall-clock budget of 150 h, 3 runs in parallel, stoppable queue with bitwise resume;
  - C1, C2 and C4 at N0 = 5,000;
  - the D4 clock;
  - D6 and D7 (contact order, piece classes).
- **§14 (2 Oct), §14.1 (3 Oct), §14.2 (9 Oct), §14.3 (10 Oct):**
  - trimmed-chord contacts (E1, E2) and the coin rule;
  - seeds 1, 2, 3, never replaced;
  - the linear control by exact scaling (F1);
  - banded C2 and C4 (F2, F3);
  - all of C1 before C2 and C4 (F4);
  - criterion 5 with a power check (F5), criterion 6 (F6);
  - run length fixed at 20,000 bins;
  - the rounding warnings accepted.
- **§15 (14 Oct):**
  - **D1:** a per-point threshold θ_i ~ U[0.5, 1.5]·θ (whitelist A3), with strike A = G·θ nominal;
  - D2: m_direct;
  - D3: saturated = above 0.8 × the ceiling;
  - D5: Pilot A2.
- **§15.1 (14 and 16 Oct):** N1–N4 (the m_direct interval, bands, early stopping), P1–P5 (pacemakers accepted and reported, the network-quiet rule, the fine scan).
- **§15.2 (18 Oct):** **the edge is defined by the undriven tail**: dies / slow fade / holds, and the window is the slow-fade band (T1). Also T4 (criterion 4 by the shift in window centre per doubling of N0), T6 (early stopping only on saturation or an m_direct interval below 0.5) and T7 (bands in tail classes).
- **§15.3 (19 Oct):**
  - **U1:** all activity counts, nothing is removed after a run; the own-echo layout test is a diagnostic only; pacemakers are reported descriptively at a rate of at least 0.1 firings per tail bin;
  - **U2:** dies = network-quiet (at most 1% of N0 in 10 bins) within the passive fade time; holds = never quiet in the tail;
  - **U3:** a 2,000-bin tail;
  - **U4:** N_max = 10,000, with C2, C4 and N_max widened in 2-step rounds on their own results until bracketed;
  - **U5:** the F2 fallback;
  - **U6:** Grid B, 23 values;
  - **U7:** the Griffiths parallel.
- **§15.4 (19 Oct):**
  - **S1:** the five sign-off readings confirmed;
  - **S2:** speed at N0 = 10,000;
  - **S3:** the criteria evaluator;
  - **S4:** the sign-off, only if S3 finds no ambiguity — **blocked by OQ-72**;
  - **S5:** Phase C commands;
  - **S6:** private GitHub backup steps.

## 4. The pre-registration (FINAL DRAFT) and what blocks the sign-off

`PREREGISTRATION.md` (with `PREREGISTRATION_SUMMARY.md`, the one-page plain-English version):
- **Phase C:**
  - seeds 1–3;
  - 20,000 bins after a 10% transient, then a **2,000-bin tail**;
  - C1, C2, C4 at N0 = 5,000; C3 at 2,000 and **N_max = 10,000**.
- **Grid** (23 values): 1.00, 1.15, 1.30, 1.35, then 1.375–1.525 in 0.0125 steps, then 1.55, 1.60, 1.65, 1.70, 1.80, 1.95. It is also in `configs/baseline.toml` as `run.final_grid`.
- **Frozen per N0** (reference geometry, seed 999):

  | N0 | dt | bin (steps) | n_ref (steps) | δ | passive fade T_fade |
  |---|---|---|---|---|---|
  | 2,000 | 4.25296e-3 | 28 | 141 | 0.28125 r_p | **40 bins** |
  | 5,000 | 3.02602e-3 | 29 | 144 | 0.28125 r_p | **53 bins** |
  | 10,000 | 2.43926e-3 | 28 | 141 | 0.28125 r_p | **68 bins** |

  The N0 = 10,000 files are already in `runs/frozen_2026-10-19/`.
- **Criteria**, per seed and requiring all 3 seeds:
  1. Window: at N0 = 5,000, the grid G whose tail fades slowly (and is not saturated) form one contiguous range.
  2. Below the window every G dies, and the lowest grid G (1.00) dies.
  3. Above the window every G holds or is saturated.
  4. A window exists at 2,000, 5,000 and 10,000, and the centre's shift per doubling is smaller from 5,000 to 10,000 than from 2,000 to 5,000.
  5. Avalanche pass test inside the window only, at most 1 of 20 surrogates, and no run UNDERPOWERED.
  6. The linear control must not satisfy 1, 2, 3 and 5 together; if it does, the result is INVALID.
- **Already known:** the pilots (seed 0) show **no window** at either size under these criteria (§7 of the pre-registration). Nothing was adjusted for this.
- **OQ-72 (blocks the sign-off).** The decision table has no precedence for overlapping rows. The evaluator's readings (`criteria.VERDICT_PRECEDENCE`) are:
  - (a) a criterion that fails for every seed beats any inconclusive one → **FAIL**;
  - (b) the control passing for every seed beats a FAIL → **INVALID**;
  - (c) the control passing in one or two seeds → **INCONCLUSIVE**;
  - (d) the N_max window is judged within its bracketed band.

  **When answered:**
  1. Record the answer in CLAUDE.md §15.5 and `OPEN_QUESTIONS.md` §10.
  2. Write it into §4 of the pre-registration, and change the evaluator if the answer differs.
  3. Mark `PREREGISTRATION.md` **"APPROVED by the author"** with the date and commit.
  4. Set `runner._PHASE_C_AWAITING_SIGNOFF = False` (IC-18), update its test, run the full suite and commit.

## 5. Speed and Phase C estimate (S2)

- **Speed with 3 workers on a quiet machine:** 33 ms per bin at N0 = 2,000, 138 at 5,000, and **about 325 at 10,000**. The 10,000 figure is 620 measured under [another project] load, scaled by the 5,000 ratio (263 loaded against 138 quiet); see `reports/speed_N10000_2026-10-19.txt`.
- **Estimate: about 58–69 h quiet** (budget 150 h). Runs are 57 h: C1 22.5, C3 at 2,000 5.1, N_max 15.3, C2 7.6, C4 6.5, assuming a window of 3 grid values. Widening rounds add up to about 8 h, finalisation 1–3 h. With [another project] running alongside, expect about ×2.

## 6. Commands for the author (S5) — usable only after the sign-off

```powershell
cd ~/sage
New-Item -ItemType Directory -Force runs\phaseC
Copy-Item runs\frozen_2026-10-19\reference_N10000.json, runs\frozen_2026-10-19\passive_fade_N10000.json runs\phaseC\
python -m sage.runner plan --phase C1 --root runs\phaseC
python -m sage.runner plan --phase C3 --root runs\phaseC
python -m sage.runner start --root runs\phaseC
```

- **Pausing:** Ctrl+C pauses safely; the same `start` line resumes.
- **Progress:** `python -m sage.runner status --root runs\phaseC`, or open `runs\phaseC\dashboard.html`.
- **After every C1 run is done:** `plan --phase C2`, `plan --phase C4`, `plan --phase C3MAX`, then `start`. Repeat the three `plan`s and `start` until each says "planned 0 new runs".
- **Verdict:** `python -m sage.criteria --root runs\phaseC` writes `verdict.json` and `VERDICT.md`.
- **Plain-English versions:** in `RUNNING.md`.
- **S6, private GitHub backup:** steps in `reports/SIGNOFF_PREP_2026-10-19_REPORT.md` §6 — website "New repository", Private, then `git remote add origin ...` and `git push -u origin master`. The author does this himself; never make anything public.

## 7. The code (key modules)

| Module | What it does |
|---|---|
| `sim.py` | Numba kernel; per-point θ_i (§15 D1); F1 scaled linear run |
| `measure.py` | m_direct with jackknife interval; m̂ with validity check; `network_quiet`, `classify_tail`, `saturation`, `pacemakers`; avalanche fits; power check |
| `runner.py` | The queue: plans for A, A2 and Phase C stages C1, C3, C2, C4, C3MAX; `prepare_frozen` (reference constants and passive fade before workers); `finalise_run` writes `measurement.json` with `undriven_tail.class`; early stopping (T6); the sign-off guard `_PHASE_C_AWAITING_SIGNOFF` |
| `criteria.py` | The evaluator (S3): per seed and criterion → PASS / FAIL / INCONCLUSIVE / INVALID; `VERDICT_PRECEDENCE` holds the OQ-72 readings |
| `echo.py` | Own-echo test (diagnostic only since U1) and passive fade time |
| `config.py`, `configs/baseline.toml` | All parameters, each citing its CLAUDE.md section. The grid, `run.n_max`, the 2,000-bin tail and the pacemaker rate are set |

## 8. Where everything lives

| File | Contents |
|---|---|
| `CLAUDE.md` | The spec, with §13 to §15.4 |
| `PREREGISTRATION.md`, `PREREGISTRATION_SUMMARY.md` | Final draft and its one-page summary |
| `OPEN_QUESTIONS.md` | §8a: live questions (OQ-72). §9: implementation choices IC-1 to IC-18. §10: every answer (§10.16 to §10.20 are the latest) |
| `RUNNING.md` | Plain-English run instructions |
| `reports/SIGNOFF_PREP_2026-10-19_REPORT.md` | S2 speed, the evaluator, OQ-72, S5 and S6 |
| `reports/PREREG_FINAL_DRAFT_2026-10-19_REPORT.md` | §15.3 build, frozen constants, estimate, run order |
| `reports/T_ITEMS_2026-10-19_REPORT.md` | §15.2: own-echo validation, pacemaker groups (OQ-71), tail options, N_max options |
| `reports/TAIL_DECAY_2026-10-18_REPORT.md` | Why the m_direct window was the self-sustaining phase |
| `reports/FINESCAN_2026-10-16_REPORT.md`, `PILOT_A2_REPORT.md`, `PILOT_A_REPORT.md`, `REPORT_2026-10-10.md` | The exploratory runs |
| `reports/*.json`, `reports/*.jsonl`, `reports/speed_N10000_2026-10-19.txt` | Their data |
| `scripts/` | The scripts that produced every report; `freeze_passive_fade.py`, `final_criteria_preview_2026_10_19.py` |
| `runs/` (git-ignored) | Pilot A (`runs/`), `explore_2026-10-10`, `pilotA2_2026-10-14`, `finescan_2026-10-16`, `layout_cache_2026-10-18`, `frozen_2026-10-19`. Do not delete |
| Phase C run folders (Stage 1 campaign) | Removed from C: on 8 Nov 2026 after checking. Backups: `<backup>\phaseC`, `<backup>\phaseC.zip`; SHA-256 list `<backup>\phaseC_sha256.txt`. The small top-level files of `runs/phaseC` stay on C: (the Stage 2a scripts read them) |

## 9. Next steps

1. Wait for the answer to OQ-72, then make the sign-off commit (§4 above).
2. The author runs Phase C himself (§6), in daytime blocks. Don't commit code while it is queued or running.
3. The author does the private GitHub backup by 25 October (S6).
4. After Phase C: run `python -m sage.criteria --root runs\phaseC` and report the verdict plainly.
