# Stage 2a — a poke's extra activity, region by region (OQ-99), 5 Nov 2026

**DEV ONLY. Report-only; nothing counts; no number locked.** 2,000 points, seed 0, G = 2.0, B2 base, A6 target 0.40. Script: `scripts/stage2a_bursts_regions_2026_11_04.py`. Data: `runs/stage2a_2026-11-02/bursts_by_region/summary.json`.

## In plain words

- **What was run:** the 2 Nov bursts again, with each region's firings recorded. That is 200 bursts each of 1 and 5 extra pokes, each followed for 300 bins against an identical twin without the burst.
- **Check:** all 5 stops reproduced the 2 Nov results bit for bit.
- **No region shows a lasting response.** In every region, at both burst sizes, the averaged extra firings never leave zero in a way both halves of the bursts agree on, with one exception: output_R after 5 pokes, bins 90–99, a dip of 7.6 firings. The windows on either side of it are not outside.
  - With 18 curves (9 regions × 2 sizes) of 30 windows each, at least one such window turns up by luck about 1 time in 10 (simulated). It is most likely luck, not a delayed effect in output_R.
- **The extra pokes show up first in the input region:** about +0.8 (1 poke) and +1.0 (5 pokes) extra firings in bins 0–19. In the other regions the first 20 bins are near zero or slightly negative (interior_1: −0.6 and −1.2). All of this is inside the burst-to-burst spread once both halves must agree.
- **What this can and cannot see:** a region's averaged response is hidden by the background's own swings. The 98% interval's half-width per 10-bin window, after the first 20 bins:

  | Region | Points | 1 poke | 5 pokes |
  |---|---|---|---|
  | input | 248 | 6.3 | 7.0 |
  | output_L | 219 | 10.8 | 12.6 |
  | output_R | 117 | 5.5 | 6.3 |
  | interior_0 | 74 | 4.1 | 4.7 |
  | interior_1 | 310 | 13.5 | 15.6 |
  | interior_2 | 188 | 8.4 | 10.1 |
  | interior_3 | 230 | 10.5 | 11.8 |
  | interior_4 | 303 | 13.0 | 15.0 |
  | interior_5 | 311 | 13.7 | 15.3 |

  So a lingering extra of under about 0.5–1.5 firings per bin per region cannot be seen. This matches the network-wide limit of about 4–5 per bin on 2 Nov.
- **The background is equal across regions:** every region fires at 0.394–0.397 per point per time unit, against A6's target of 0.40. This includes output_L (219 points) and output_R (117 points). A6 evens out the regions' rates, as it does for dense spots (4 Nov).
- **The averaged curves alternate in sign** from one 10-bin window to the next (for example output_L +8.2, −9.6, +8.3). This is the hum's wave cycle of about 20 bins, slightly shifted by the burst. None of it is outside the spread.

## What this means for the rule book (no change made)

- P2 (the response) is judged network-wide. Per-region curves stay report-only (OQ-97 option 3). At 200 bursts they are too noisy to judge on.
- The anti-cheat guard's "no region silent" check is met: every region fires at the target rate.
