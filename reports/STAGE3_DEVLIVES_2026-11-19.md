> **Stage 3: in development, no results claimed.** Nothing here is a counted run.

# Stage 3 dev lives, 19 Nov 2026

**Dev only, never counts.** These were 30 lives, 10 on each of dev layouts 101, 102 and 103:
- the 19 Nov move rule (the side that fires more moves Sage; a tie stays still);
- learning off (nothing learns: no learning rule is built);
- death at zero;
- the signal's average starting at the resting drain.

They ran from a pinned copy at commit d067b3f in 1 h 25 min (3.8 h of compute, about 5.8 s per move window with three at once). Figures are in `reports/stage3_devlives_2026-11-19/`; the numbers are in `summary.json` there.

**Dev shortcuts, stated:**
- Each life started from the layout's settled state from the 18 Nov dev check, which was settled under the old move rule.
- The energy numbers are dev values: move cost 0.02, and the firing cost set so the settled firing alone would empty the tank in 100 windows.
- Point death in the final stretch is not built. Firing cost is scaled by all / living points, so it would not change the spend.
- Any number later set from these lives is "decided after seeing data".

## Plain words first

1. **Sage now moves almost every window.** It moved in 99.4%, 99.4% and 99.7% of windows. Exact ties were 0.3–0.6%, as the author expected, so staying still is now rare. Moves were close to half left and half right: 48%, 51% and 49% left.
2. **Without learning, Sage finds food about as often as luck.** It reached 40% of foods on layout 101 (19 of 48), 0% on 102 (0 of 10) and 42% on 103 (22 of 53). A random mover at the same move rate reaches about 36–37%; the luck table says 34%. The counts are small. Layout 102's lives each saw only one food that ran its course, so its 0 of 10 says little.
3. **Lives are short at the dev energy numbers.** Moving every window now costs 0.02 per window, twice the firing drain of 0.01. So a Sage that never eats dies at window 34, having seen only 2 foods, the second still out at death.
   - 19 of 30 lives died at exactly 34 windows.
   - The others lasted 67–400 windows because they ate (1–11 meals). One life on layout 101 reached the 400-window cap.
   - The median life was 34, 34 and 67 windows; the random mover's median is 34.
4. **The four-phase test cannot work at these numbers.** A learning-off life sees about 2 foods, and part 3 (improves with experience) needs many episodes per life. The energy numbers must give a learning-off Sage room for many episodes before it dies. This is the main input to the rule-book proposal (`STAGE3_RULEBOOK_PROPOSAL.md` §0 and §10).
5. **The watch window works on these lives.**
   - It followed running lives live and replayed finished ones.
   - It recorded one clip by the declared rule "first meal": layout 103, life 0, bins 1,917–3,834, 32 s at 60 bins/s. The clip is labelled; its sidecar holds a checksum of the frames it came from; it is logged in the clip log.
   - A still from the replay is `reports/stage3_devlives_2026-11-19/watch_window_meal_L103_life00.jpg`, and the clip's sidecar is beside it. The 24 MB clip itself stays in the run folder: `..\sage-s3dev2\runs\stage3_devlives\clips\`, not in git.

## 1. Per layout

| | layout 101 | layout 102 | layout 103 |
|---|---|---|---|
| lives (died / reached the cap) | 10 (9 / 1) | 10 (10 / 0) | 10 (10 / 0) |
| life length, move windows | 34 ×7, 67, 267, 400 | 34 ×10 | 34 ×4, 67 ×2, 101, 167 ×2, 366 |
| median life (random mover) | 34 (34) | 34 (34) | 67 (34) |
| move rate | 99.4% | 99.4% | 99.7% |
| tie rate (stay still) | 0.6% | 0.6% | 0.3% |
| left share of moves | 48% | 51% | 49% |
| foods reached / foods that ran their course | 19 / 48 = 40% | 0 / 10 = 0% | 22 / 53 = 42% |
| random mover at the same move rate | 36% | 37% | 37% |
| luck table (moves every window) | 34% | 34% | 34% |
| firing drain per window | 0.0101 | 0.0101 | 0.0101 |

Notes:
- "Ran their course" means eaten or vanished. A food still out when Sage died is not counted, for Sage or for the mover.
- The random mover is 20,000 simulated lives per layout. It moves at the layout's measured move rate, with the same world timing, the same firing drain per window as the lives, the same move cost, food value, death at zero and cap.
- The random mover reaches food a little more often than the luck table (36–37% against 34%). Both get 10 moves per food. The difference is in what is counted: a food still out when the mover dies is left out. A mover is most likely to die while it is failing to reach food, so leaving those foods out lifts the share a little. Sage's share is counted the same way, so the comparison is fair.

## 2. What this means for the energy numbers

- Spend per window when moving: about 0.01 for firing plus 0.02 for the move, so about 0.03. The tank (set-point 1) lasts about 33 windows with no food.
- Food: 1 per meal, at most one food every 20 windows if missed (10 windows out, plus a gap of 10). A learning-off Sage reaches about 1 in 3, so it gains about 1/60 per window against a spend of 1/33. It dies.
- A Sage that always reached food would gain about 1 per 13 windows (3 steps plus a gap of 10), against 13 × 0.03 = 0.4 spent. It would live indefinitely.
- So "lives about 2× longer" is easy to tell from "dies at 34", but "improves with experience" has almost no episodes to work with.

The rule-book proposal gives options for the move cost and the firing cost that keep a learning-off Sage alive for many episodes.

## 3. The watch window on these lives

- **Live:** while the lives ran, the window followed the running life on each layout as it was written (frame every 10 bins). It showed the real structure (2,000 points, every thread's real path), firing, the track, the tank, hunger, the last move with its L/R counts, and the signal.
- **Replay:** a finished life can be scrubbed and played at 30–240 bins per second.
- **Clip:** `clip_0001`, chosen by the rule "first meal" (from one window before the food appeared to one window after the meal). Its label says "does not count" and gives the run, commit, layout, bins, speed and rule. The sidecar records the SHA-256 of the 6,299,357 frame-file bytes it was rendered from.
  - One trial clip from a 3-window scratch life was also made while building; it lives in the scratchpad, not in the run folder.
- **Watch-only:** tested. A life with frames equals the same life without them, bit for bit; the frame file after a resume equals the one from an unbroken life; the server only reads, binds to 127.0.0.1, and never overwrites a clip.

Steps for the author: `WATCHING_STAGE3.md`.
