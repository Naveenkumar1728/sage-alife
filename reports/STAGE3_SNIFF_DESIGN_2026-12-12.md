> **Stage 3: in development, no results claimed.** Nothing here is a counted run.

# Stage 3 — "sniffing": design review and options (12 December 2026)

**Design only. Sage was not run.** The estimates come from the dev layouts' wiring (delays, losses and the contact rule) and from saved data. Nothing here is on the whitelist. No rule, lock or verdict is changed.
Report: `~/sage-stage3\reports\STAGE3_SNIFF_DESIGN_2026-12-12.md`

> **Update, 13 Dec 2026:** step 0 has run (`STAGE3_STEP0_2026-12-13.md`). Two estimates in §1a were off: a lone
> strike fires a free 1-hop point about 25% of the time, not 56–68%, and strikes that land together do
> give some extra firings.

## In plain words

- **The bunch does not stay together.** A perfect sniff is already smeared over about 20 steps at 1 hop, 290 at 2 hops and 350 at 3 hops. Firing is decided within one step.
- **There is little to coincide.** Only 20% of the 1-hop points that get nose strikes get them from two or more nose points on the same side. At 2 and 3 hops it is about 14%. Bunching cannot make strikes coincide at a point with one supplier.
- **So sniffing alone will probably not carry the lean to 3 hops.** It is still a clean, cheap test, because it changes only the world's timing.
- **The recorded finding needs a caution, and it is my wording that caused it.** "Several waves in the same step" does not have to mean several strikes. I counted pieces of waves, including small ripples from the hum and echoes. The wiring says one fresh strike alone reaches about 80–85% of a typical 1-hop threshold.
- **The evidence for a lower A6 target has gone.** Recounted by firings, none of those saved quiet runs carries a real lean.
- **Suggested first step:** an 11-minute replay that shows what happens to each nose strike at a 1-hop point. It decides whether sniffing or a fading memory addresses the real cause.

## Terms (one line each)

- **Step / bin / window:** the smallest tick; 29 steps; 213 bins (one move).
- **Poke:** the world makes one nose point fire. A poke on a resting point does nothing.
- **Strike:** what a firing sends down each of its threads. **Wave:** any value arriving on a line in one step: a strike, a piece of one, an echo or hum.
- **Sniff (bunch):** a group of pokes close together in time. **Bunch width:** how long the group lasts.
- **Hop:** one thread away from the nose. **Relay:** a point that fires and so passes the signal on.
- **Coincidence:** strikes that land in the same step, or close enough for their echoes to overlap (about 7–8 steps).
- **Threshold:** the activation a point must exceed to fire. **Rest period:** 146 steps (5 bins) after a firing, when it cannot fire.
- **Hum:** the network's own background firing. **A6:** each point slowly adjusts its threshold to keep its rate at a target.
- **a2:** random calming points (20%) that raise their thread neighbours' thresholds for a while. They send no strike.
- **Plain sum:** activation = the sum of the pressures at a point's contacts in this step.
- **Counted lean:** how much more a group fires on the food's side, counted over all firings. 0 = no preference.
- **SE / z:** the size of chance variation; the result divided by it.
- **Luck-pass / luck-fail:** the chance of passing with no real effect / of failing with a real one.

## 1a. Does coincidence survive the trip?

Best case: all working nose points of one side fire in the same step, and every relay fires at once on its first strike. Three layouts, both sides, plain sum + a2. Calming points are left out, since they send no strikes.

| | 1 hop | 2 hops | 3 hops |
|---|---|---|---|
| First arrival, middle 80% of points (steps) | 21–42 | 49–335 | 80–435 |
| Points with 2+ same-side suppliers | 20% (of 100) | 14% (of 168) | 13% (of 253) |
| At those points: gap between first and last strike (typical) | 7.5 steps | 14 steps | 14 steps |
| Chance two strikes land in the same step | 0% | 0% | 3% |
| Chance they land within 2 steps | 17% | 10% | 14% |

- The pair chances rest on only 20–34 points per hop, so they are rough.
- The long spread comes from the few long threads.
- **At 1 hop,** strikes from one sniff can partly overlap, because a strike echoes inside a point for about 7–8 steps.
- **At 2 and 3 hops,** the gaps are wider than the echo, so most of the overlap is gone. Real relays do not fire at once or every time, so the truth is worse than this table.

**What a bunch would do at 1-hop points with 2+ suppliers** (estimated firings per bunch):

| Layout | Strikes far apart (sum) | Bunch of 8 steps | Bunch of 1 bin | Bunch of 5 bins |
|---|---|---|---|---|
| 101 | 0.85 | 0.81 | 0.77 | 0.57 |
| 102 | 0.83 | 0.78 | 0.76 | 0.61 |
| 103 | 1.49 | 0.94 | 0.93 | 0.86 |

- **Bunching gives no extra firings here.** It makes one firing likelier, but two strikes inside one rest period can give only one firing. Strikes also carry a + or − sign, so some cancel.
- **These firing chances are too high, so read only the comparison.** The model says a lone strike fires a point about 56–68% of the time. Saved data says a 1-hop point receives about 5 strikes per firing, so at most about 20% of strikes can be triggering one. The model leaves out resting points and calming in the moment.

**Pokes are also lost at the nose.**
- Each nose point can fire once per rest period, so a sniff gives at most 8 firings however many pokes it holds.
- At smell 1×, 1 step from food, a window has about 500 pokes. With 15 sniffs per window that gives about 85 poked firings; with 30, about 150.
- So "same number of pokes" is not "same number of nose firings". The probe needs a control for that.

**A side finding: the nose partly calms its own neighbours.**
- Of the 8 nose points per side, 1–3 are calming points by chance.
- They reach 7–18 of the 44–52 one-hop points. In a sniff, that calming would arrive together with the strikes.
- This fits the small lean *away* from food at 1 hop at smell 5×, and it is uneven: layout 101 has 2 and 3, layout 103 has 1 and 3.

## 1b. A caution on the recorded finding

- **Recorded (the author, accepted):** points have no memory between steps, and firing needs several waves landing in the same step.
- **Still true:** activation starts fresh every step. Waves can echo inside a point, so there is a short physical trace of about 7–8 steps.
- **Not shown:** that several *strikes* are needed. My 10 Dec count ("5+ waves in about 70% of firings") cannot tell several strikes from one strike plus small ripples. The biggest single wave was typically about half the threshold.
- **So "scattered strikes barely change firing because they don't coincide" is one explanation of three:**
  1. they land while the point is resting or calmed;
  2. they are too small without help (the coincidence story);
  3. they do fire the point, but only replace a firing the hum would have caused soon after.
- **Sniffing helps only with the second.** Saved data cannot separate them, because it holds no firing times.

## 1c. Step 0: a short replay to find the cause

- **What:** replay the 3 saved plain-sum + a2 controls at smell 1× (layouts 101–103) and save the time of every firing. No rule changes. Each must match its saved run exactly.
- **Readout, for every nose strike reaching a 1-hop point:**
  - the share that lands on a resting point;
  - for the rest, the chance of firing within 10 steps, against the same point at random times;
  - the same for two nose strikes within 8 steps;
  - firings over the next rest period, to see whether the strike added one or only moved one.
- **Declared reading:**
  - Sniffing has a case if a pair within 8 steps adds clearly more firings than two lone strikes (z ≥ 3, and higher on all 3 layouts).
  - If lone strikes fire points but add nothing over the next rest period, the cause is replacement. Then neither sniffing nor memory addresses it.
- **Cost:** about 11 minutes, 16 with margin.

## 1d. The sniff probe (declared, not built, not run)

**How the sniff works.**
- The world draws its usual scattered pokes: same random stream, same points, same total per window.
- It then moves each poke into the sniff that ends its cycle.
- One fixed clock, set by the world, runs in every window, food or not. Both noses share it. It never depends on the food's side or distance.
- As today, only the food's side receives smell. The sniff changes *when*, never *which side* or *how many*.

| Setting | Values | Why |
|---|---|---|
| Rhythm | 30 sniffs per window (every 7.1 bins), or 15 (every 14.2 bins) | both longer than the 5-bin rest period, so nose points recover |
| Bunch width | 8 steps | the length of a strike's echo, so it is the best case |
| Wider bunch (only if 8 steps passes) | 1 bin | shows how exact the timing must be |
| Smell | 1× and 5× | as before |

**Controls**
- **Scattered pokes (today's world):** the saved runs are used. One run per layout is repeated and must match exactly.
- **Out-of-step sniffs:** the same rhythm, width and pokes, but each nose point has its own fixed random offset. Each nose point is poked the same way, so only the togetherness is removed. This is the control that tests the author's idea.

**Readout:** counted lean at the nose, 1, 2, 3, 4 and 5+ hops and the muscles; moves toward food; nose firings; hum per window; and how strongly the whole network follows the sniff rhythm.

**Pass (per rhythm and smell), declared now.** All of these:
1. **Hum holds:** every window is within 0.75–1.25 × target.
2. **Lean arrives:** the counted lean at 1, 2 *and* 3 hops is above 0, with z ≥ 3 pooled and the right sign on all 3 layouts.

Requiring all three hops is stricter than the old reach rule. It stops a lucky far hop from passing.

**Reported separately**
- **"Togetherness is the cause":** sniff minus out-of-step lean at 3 hops has z ≥ 3. Without this, a pass does not support the coincidence idea.
- **"Reaches the muscles":** the muscle's counted lean has z ≥ 3 and the right sign on all 3 layouts.
- **Moves:** chance is about 48%, ±7 points per condition.

**Luck rates**
- **Luck-pass:** I shuffled the food sides 20,000 times in the saved control runs. Hop 3 alone passed in 0.11–0.14%. All three hops together passed in none. Over the 4 conditions that is well under 0.5%. The shuffle ignores that food sides come in blocks of 10 windows, so the probe will repeat it with whole blocks.
- **Luck-fail:** at most about 5% if the true lean at each hop is 5.3 SE. At today's spread that is about 0.02 at 1 hop, 0.010 at 2 hops and 0.008 at 3 hops. Smaller leans can be missed. Sniffing may widen the spread, so this is recomputed from the run.

**Cost**

| Version | Runs | Time | With margin |
|---|---|---|---|
| **Small (suggested):** 2 rhythms × 2 smells × 3 layouts, each with sniff and out-of-step, + 3 identity checks | 27 | 1.5 h | 2.2 h |
| With the 1-bin width added (sniff only) | 39 | 2.1 h | 3.2 h |

It needs a small dev switch in the world code plus tests. Sage's own code is untouched.

## 2. The four ideas side by side

| | What it changes | New whitelist item? | Authoring risk | Cost (with margin) |
|---|---|---|---|---|
| **Sniffing** | Only when pokes arrive | Yes: a world/body rhythm | Low, if it is even and on a fixed clock | 2.2 h |
| **(B) Fading memory** | How a point reads its input: recent steps add up | Yes: changes A3's firing rule | Low: same for every point, no side. The memory length is a chosen number | 2.2 h |
| **(2) Lower A6 target** | One number: 0.45 → 0.25 or 0.15 | No, but the author must approve the number | None beyond choosing it | 3.5 h |
| **(3) Random inhibitory points** | Strike sign set by point type, *and* a signed activation | Yes, two | Low if placed at random; never between the sides | 4.5 h plus kernel work |

**(B) Fading memory**
- **Why it fits:** strikes within about a bin would add up, so a gap of 14 steps no longer matters. It tackles the spread that defeats sniffing. One strike would reach about 0.17, against thresholds of 0.36–0.47, so it would take 2–3 strikes, or one plus the hum.
- **Why the 27 Nov version swung:**
  - Near silence, A6 lowered the thresholds by about 0.25% per window for many windows. Then the network lit up all at once at 2–3× target, A6 raised them, and it collapsed.
  - Memory strengthens this: more firing leaves more stored input, which makes more firing.
  - It was also started badly. The runs began at 0.90–0.95 × thresholds, close to silence in the scan (0.2 × the target rate or less). The scan found middle rates at about 0.75–0.85 ×.
- **Would a2 + A6 settling change that? Possibly; it is untested.**
  - *For:* a2 pushes back within about a rest period, far faster than A6, so it can damp a sudden ignition. It also steadied the plain sum. A start in the middle range avoids the long silence.
  - *Against:* the plain sum was already stable without a2; the leaky sum was not. If no steady middle state exists, A6 will keep swinging.
- **Cheap check:** settle leaky + a2 from 0.8 × thresholds, at most 400 windows, 3 layouts. Stop there if any layout still swings. The probes run only if the hum holds.

**(2) Lower target**
- **The saved support has gone.** The quiet probe's two long reaches (3 hops, 4 hops) used the old index. Counted by firings they are +0.004 and +0.001.
- Over all 8 lower-target conditions, the largest counted lean at 2–4 hops is +0.010, and it comes with a 1-hop lean *away* from food.
- Those runs used the built rule, not the plain sum, so this is weak evidence rather than a disproof.
- For the other side: after the strongest dim, with firing at 0.32 × target, the plain sum did carry a real 2-hop lean. A permanently quiet network also risks the hum dying.

**(3) Random inhibitory points**
- **My earlier proposal was incomplete.** Strikes already go out as + or −, depending on the local wave, and the plain sum ignores the sign. So a "negative strike" would excite just as much.
- Real inhibition needs a signed activation too. The signed version with fading memory died on 27 Nov, stuck at A6's lowest allowed threshold. A signed sum without memory has not been tested.
- a2 already gives 20% random calming points, a mild form of the same idea.

## 3. Suggested order

1. **Step 0 replay first (16 minutes with margin).** It tells us which of the three causes is real, and it can save hours of probes.
2. **Then the idea that matches the cause:**
   - *pairs of strikes help:* the small sniff probe, since it leaves Sage's rules alone;
   - *strikes too small or too spread:* leaky + a2, settle check first. If it settles, add sniffing on top; the two suit each other;
   - *replacement or rest:* neither. Stop and rethink, because more or better-timed strikes would not add firings.
3. **Lower target and inhibitory points last.** The first lost its evidence; the second needs two rule changes.

If the author prefers to skip step 0, the small sniff probe is a fair test of the idea by itself. I expect it to fail at 3 hops.

**Decision for the author:** run step 0 (3 replays, about 16 minutes, no rule changes)? Yes / no.

## Corrections to my earlier reports

- **10 Dec, dim probe:** "timing, not count" was too strong. See 1b.
- **6 and 10 Dec, strike counts:** in the a2 rows I counted strikes from calming points, which send none. Those rows of the whisper ratio and response slope are therefore off. The rows without a2 are unaffected, and they support the same conclusions.
- **6 Dec, option 3:** incomplete, as above.

## Limits

- The wiring estimate follows a strike only inside the point it reaches, splits the hum over contacts at random, and looks at one best step per bunch.
- All readings were made after seeing earlier data. 3 dev layouts; the food never moves and Sage's energy is held.
- Nothing here shows anything about meaning, cognition or consciousness.

## Files

- Numbers: `~/sage-stage3\reports\stage3_sniff_design_2026-12-12\estimate.json`
- Script: `~/sage-stage3\scripts\stage3_sniff_estimate_2026_12_12.py`
