> **Stage 3: in development, no results claimed.** Nothing here is a counted run.

# STAGE3_RULEBOOK_PROPOSAL.md — the Stage 3 rule book (pre-registration), PROPOSED

**PROPOSAL — NOTHING LOCKED.** Written 19 Nov 2026 on the author's request, after the 19 Nov dev lives. Every number below is an option for the author; the recommended option is listed first. Nothing here changes Stage 1 (frozen `PREREGISTRATION.md`) or Stage 2a (closed, FAIL).

A pass in Stage 3 would show only what this substrate does in this world. It would show nothing about meaning, cognition or consciousness.

## 0. What blocks a lock (decide these first)

**Decided since (19 Nov, later; `STAGE3_SPEC_DRAFT.md` §1, §3.33):**
- tank 3 (item 3, option 1);
- pass bars 1.5× lifetime and 1.2× improvement (§6), stated openly as below the hoped-for effect and chosen from luck-fail;
- damage starts in the bottom 20% of the reserve (item 2, where; how fast is still open);
- the resting drain includes moves;
- about 40 pairs per layout on 3 layouts, recomputed on the counted learning-off lives before the lock.

The learning rule is now built as a dev version (`STAGE3_SPEC_DRAFT.md` §3.30), with its numbers still open. Still open: whether 3 is also a cap (§3.33 item 1), the damage rate, the set-point drift, and the learning numbers.

The rule book cannot be locked until the learning rule exists, because the four-phase test compares a learning Sage with its learning-off twin.

1. **The learning rule itself** (living threads, §3.8; drive relief, §3.6; the trace fade time, §3.25). None of it is decided or built, and all of it needs whitelist entries.
2. **Damage:** where the final stretch of the reserve starts (§3.29), and how fast and which points die there (§3.7 item 2).
3. **The energy numbers.** The dev numbers are too harsh: a learning-off Sage dies at window 34, having seen about 2 foods (§10), so part 3 has nothing to measure. Options, each checked with the random mover (moving every window, 2,000 simulated lives):
   1. **A bigger tank: set-point and starting energy 3 food units**, costs unchanged (move 0.02, firing about 0.01 per window). *Recommended:*
      - a learning-off-like mover still always dies, with a median life of 200 windows (10%–90%: 100–466) and about 10 foods;
      - the balance between what luck earns and what living costs is unchanged, so "dies without skill, lives with it" stays sharp;
      - hunger rises more gently (it spans the whole tank).
   2. **Set-point 5:** a median of 366 windows and about 20 foods. *Could go wrong:* about twice the cost of option 1.
   3. **A cheaper move (0.01), tank 1:** a median of 100 windows, but the spread is wide (50–1,195) and 7% of movers never die within 2,000 windows. *Could go wrong:* near the break-even point, lifetimes become a lottery.
   - *Not recommended:* cutting both costs to 0.005. A random mover then survives (only 21% die in 2,000 windows), so "lives 2× longer" means nothing.
   - Also open here: the energy cap above the set-point (§3.16). Without a cap a lucky Sage can bank food without limit; with option 1, a cap of 2 × the set-point is one candidate.
4. **The set-point's drift** (L1 says it drifts; the dev build keeps it fixed).
5. **The learning-off lives** must be run under the locked physics before the life cap, the number of lives and the luck-fail margins can be set. Every number set from them is "decided after seeing data" and is stated so (18 Nov item 4).

Order: decide 1–4 → build → re-settle the layouts → run the learning-off lives (counted as the baseline, rules for them locked first) → lock the rest of this book → run the learning lives.

## 1. Already decided (not open)

- World: a 1-D track with no ends; food 3 steps away; smell linear up to 20 per time unit at 1 step; food vanishes after 10 move windows; sides in blocks of 10, equal left and right.
- Moving: the output side that fires more in a move window moves Sage one step; an exact tie stays still, free (19 Nov).
- Energy: one number outside the network. Only eating adds, all at once. Firing (scaled by all / living points), moving and sound cost. Hunger pokes into the body region rise as energy falls below the set-point. Sage uses all of it and dies at zero, never revived (19 Nov).
- Good/bad signal: change-based, its average starting at the resting drain from settling; it goes only to the thread changes.
- Substrate: Stage 2a's locked A6 + B2, G 1.45, mirrored layout, no background pokes.
- Settling: 2.5 τ_θ once per layout, saved before any life; every life is a fresh copy of it.
- Baselines: each life's learning-off twin (main), and a random mover matched to Sage's measured move rate.
- Many lives, judged per layout; rules locked before any counted life; learning-off lives first.

## 2. Layouts

- **(a) Which layouts.**
  1. **Seeds 20, 21, 22, mirrored, never run.** *Recommended:* fresh, and the same seeds the 2a follow-up used, so nothing about them has been tuned here. (Layouts 101–103 are dev only and are never counted.)
  2. Seeds 30–32 (never used anywhere).
  3. Five layouts (20–24). *Could go wrong:* about two thirds more cost; more power to see layout-to-layout spread.
- **(b) How layouts combine into a verdict.**
  1. **A part passes only if it passes on every layout;** layouts disagreeing → INCONCLUSIVE. *Recommended:* the Stage 1 rule ("all seeds") and the 2a rule.
  2. At least 2 of 3 layouts. *Could go wrong:* a looser test; a single good layout plus luck can pass.

## 3. Settling

- 2.5 τ_θ per layout, as decided, **re-run under the locked rules** (the 18 Nov settled states used the old move rule and are dev only).
- Refuse to start lives if the settling check fails (P1a: rate within 0.05 of target and threshold drift < 5% per τ_θ over the last half). The 18 Nov dev check passed on all three dev layouts.
- During settling the world runs as in a life; energy is held; learning and damage are off. The resting drain is measured over the last 0.5 τ_θ.

## 4. Lives

- **(a) Lives per layout** (each learning life has one learning-off twin with the same world seed):
  1. **Set by the luck-fail calculation (§8)** on the counted learning-off lives. *Recommended.* The dev lives suggest at least 40 pairs per layout, and more where lifetimes vary widely (§10).
  2. A fixed 40 pairs per layout.
  3. A fixed 60 pairs per layout. *Could go wrong:* about 1.5× the cost of option 2.
- **(b) Life cap** (a life that reaches it is censored, not dead):
  1. **4 × the learning-off median lifetime**, rounded up to whole blocks of 10 food episodes. *Recommended* (§3.19 7(b)).
  2. 3 ×. *Could go wrong:* tight for a 2× test.
  3. A fixed 1 τ_θ (400 windows). *Could go wrong:* may be far too long for a learning-off Sage (dev lives last tens of windows), so mostly wasted.
- **(c) World seeds:** life k on layout s uses world seed s × 1000 + k, for both twins. The random mover uses its own stream.

## 5. The "food rarer" switch (part 4)

- **(a) What changes:** the gap before the next food, 10 → 20 windows (decided meaning: rarer = longer gap, §3.25).
  1. **10 → 20.** *Recommended.*
  2. 10 → 30. *Could go wrong:* may simply starve every Sage, learning or not.
- **(b) When:**
  1. **After a declared number of food episodes** (for example 30, three whole blocks), counted per life. *Recommended:* every life switches at the same point of its own experience, and measured stretches hold whole blocks.
  2. At a fixed window. *Could go wrong:* short lives never reach it.
- Lives that die before the switch are counted in parts 1–3 and reported as "did not reach the switch" for part 4.

## 6. The four parts, with pass conditions (per layout)

A part is evaluated per layout. Whether all layouts must pass is §2(b).

**Part 1 — lives clearly longer (about 2×) than its learning-off twin.**
- Measure: lifetime in move windows (censored at the cap).
- Pass:
  1. **The median lifetime of the learning lives is at least 1.5 × that of their twins, and a one-sided log-rank test gives p < 0.05.** *Recommended:* a Sage that truly lives 2× longer should pass. A bar of exactly 2× fails such a Sage up to about half the time by luck, because its measured ratio lands below 2 that often (the 2a lesson, seen again in §10).
  2. The same with a bar of 2×, and more lives to compensate. *Could go wrong:* on the widest dev layout, 40 pairs still failed a true-2× Sage 25% of the time.
  3. The restricted mean lifetime (up to the cap) ratio ≥ 1.5, with a bootstrap interval excluding 1.

**Part 2 — beats a random mover.**
- Measure:
  1. **The share of foods reached** (meals / foods resolved). *Recommended:* it measures finding food, not just surviving, and does not depend on life length.
  2. Lifetime.
- Random mover: 20,000 simulated lives per layout, moving at the learning lives' own measured move rate (so a mover that moves as often as Sage, but blindly), with the same world timing, the same drain per window, move cost, food value, death at zero and cap.
- Pass: the learning lives' pooled reach share exceeds the mover's by a one-sided test with p < 0.05 (a block bootstrap over lives), **and** exceeds the learning-off twins' share.

**Part 3 — improves with experience.**
- Measure: reach share in the last third of each life's food episodes before the switch, against the first third. Only lives with at least 9 episodes before the switch count (at least 3 per third).
- Pass:
  1. **The pooled late/early ratio ≥ 1.2 and a one-sided paired test (Wilcoxon over lives) p < 0.05; the twins' ratio is reported next to it and must not pass the same test.** *Recommended:* the bar sits below the improvement a good Sage is meant to show (1.5×). In the dev check a bar equal to the true effect failed a good Sage about half the time.
  2. The same with a bar of 1.5. *Could go wrong:* about 50% luck-fail for a Sage that truly improves 1.5×.
  3. A positive rank trend over episodes, p < 0.05.
- It needs many episodes per life. At the dev energy numbers a life has about 2 episodes, so this part cannot be tested at all (§0 item 3).

**Part 4 — recovers when food becomes rarer.**
- Measure: the reach share in the first block of 10 episodes after the switch and in the third block after it, against the last block before it.
- Pass:
  1. **The third block after the switch has a reach share at least 80% of the last block before it, pooled over lives that reach it, and a learning-off twin comparison shows the learning lives survive the switch longer (log-rank p < 0.05).** *Recommended.*
  2. Only the 80% share rule. *Could go wrong:* a Sage that never learned anything also "recovers" to its own (low) level.
- Note: if food is rarer, the reach share (not the meal rate) is what can recover; the meal rate falls by design.

**Verdict.**
- **PASS:** all four parts pass on every layout (or as §2(b) says).
- **FAIL:** any part fails on every layout.
- **INCONCLUSIVE:** anything else, including layouts disagreeing or a part that is underpowered (§8).

## 7. Reported only (never changes Sage or a verdict)

- Gradient of control C (§3.26), with its honesty check (food side, must be about 0).
- The re-anchoring watch (§3.27), around the switch.
- Quiet spells (A6 option (a)), tie rate, move rate, left/right balance, firing per region.
- Damage: points lost per life and the spend before and after each death.
- The pacemaker count (as in Stage 1/2a reporting), and the threshold drift during lives.
- Clips: by the declared rule (first meal, meal nearest the middle, last 60 s), logged, none deleted.

## 8. Luck-fail rates

Two errors are calculated for each part and for the whole verdict:
- **A good Sage fails by luck:** with a planted true effect (learning lives truly 2× longer; a true reach share that truly beats the mover by a declared margin; a true 1.5× improvement), how often the test still fails. Target ≤ 5% over all parts together.
- **A learning-off Sage passes by luck:** with no effect at all (learning lives drawn from the twins' own distribution), how often the part passes. Target ≤ 5% per part (the test level).

Method: resample the learning-off lifetimes and episode outcomes (once they are measured under the locked rules), plant the effect, and run the exact tests 2,000 times per setting. The number of lives per layout is the smallest that meets both targets.

Preliminary numbers from the 19 Nov dev lives (dev only, old dev energy numbers): see §10.

## 9. Order of runs

1. Re-settle the three counted layouts (2.5 τ_θ each).
2. Learning-off lives (the twins), all layouts. Then set the cap and the number of lives from them, stated as "decided after seeing data", and lock this book.
3. Learning lives, same world seeds.
4. Run the evaluator; write the verdict.

## 10. Preliminary numbers from the 19 Nov dev lives (dev only, never counts)

From `reports/STAGE3_DEVLIVES_2026-11-19.md` and `reports/stage3_luckfail_2026-11-19.json`. These are dev layouts at dev energy numbers, so they only show the shape of the problem. Every number is redone on the counted learning-off lives.

**The learning-off lives:**
- 30 lives (10 per layout).
- Sage moves 99.4–99.7% of windows.
- It reaches 0–42% of foods, about the same as a random mover (36–37%).
- The median life is 34–67 windows, and 19 of 30 lives died at exactly 34.

**Luck-fail, part 1** (2,000 repeats; "good" = an independent draw from the learning-off lifetimes × 2; bar = median ratio, plus log-rank p < 0.05):

| pairs per layout | layout 101, bar 2× | layout 101, bar 1.5× | layout 103, bar 2× | layout 103, bar 1.5× |
|---|---|---|---|---|
| 10 | good fails 33%, off passes 1.1% | 33%, 2.4% | 57%, 4.2% | 51%, 4.8% |
| 20 | 12%, 0.3% | 10%, 0.6% | 40%, 2.6% | 33%, 4.6% |
| 30 | 3.3%, 0.1% | 3.6%, 0.3% | 32%, 1.4% | 21%, 4.3% |
| 40 | 1.0%, 0% | 1.6%, 0.2% | 25%, 0.9% | 16%, 3.3% |

- Layout 102 cannot be used for this: all its lives lasted exactly 34 windows, so any planted change passes and no learning-off draw ever does.
- A true 3× Sage fails less: 0.8% at 40 pairs with the 1.5× bar on layout 103.

**Luck-fail, part 2** (a binomial model; good = learning-off share + 0.15; a pooled bootstrap over lives):
- At 3–7 episodes per life, a good Sage fails 4–23% at 20 pairs and 0–6% at 40.
- A learning-off Sage passes about 5% of the time: the test level, as designed.

**Luck-fail, part 3** (good = 1.5× the learning-off share, at least +0.15, with a bar of 1.5×):
- With 3 episodes per third, a good Sage fails about 50% of the time, whatever the number of lives.
- Two causes:
  - the bar equals the true effect;
  - too few episodes per life.
- Hence the recommended bar of 1.2× (§6) and a bigger tank (§0 item 3).

**What this means:**
- The verdict needs every part on every layout, so its luck-fail is roughly the sum of 12 part-layout fail rates. To keep it at 5% or less, each part-layout must fail a good Sage about 0.4% of the time or less.
- At the dev numbers, that would need well over 40 pairs per layout on a layout like 103.
- A bigger tank (§0 item 3, option 1) gives each life about 10 episodes and spreads lifetimes less, which should cut the number of lives needed. This must be re-estimated on the counted learning-off lives.

**Cost, rough** (from the dev speed of 5.8 s per window with three at once, ×1.5 margin):
- With the recommended tank of 3, a learning-off life is about 200 windows and a learning life (2× longer) about 400.
- 40 pairs on 3 layouts: (120 × 200 + 120 × 400) windows × 5.8 s / 3 ≈ 39 h, ×1.5 → **about 58 h**.
- Plus settling, about 2.5 h for 3 layouts.
- With 60 pairs: about 87 h.
- The life cap adds cost only for lives that reach it.
