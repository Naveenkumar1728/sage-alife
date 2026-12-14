# Stage 1 in plain English: what counts as PASS, FAIL or INCONCLUSIVE

*A one-page companion to `PREREGISTRATION.md` (APPROVED by the author, 20 October 2026). If the two ever disagree, `PREREGISTRATION.md` wins.*

**The question.** Is there a narrow, findable range of the strength setting G where Sage sits right at the edge between activity dying out and activity keeping itself going?

**How each run is judged.** Every run is poked for 22,222 bins, then the pokes stop and we watch for 2,000 more bins. A stretch of 10 bins is "quiet" when at most 1% of the network fires in it. Every firing counts, including small groups of points that keep each other going.
- **Dies:** the network goes quiet about as fast as the passive network forgets a single firing. That limit is 40 bins at 2,000 points, 53 at 5,000 and 68 at 10,000.
- **Holds:** the network never goes quiet in the 2,000 watched bins.
- **Fades slowly:** in between. It does go quiet, but later than the limit.
- **Saturated:** while being poked, the network fires at over 80% of the most it physically can.

**The plan.** Three network layouts (seeds 1, 2, 3) are each run at 23 values of G from 1.00 to 1.95, with very fine steps between 1.375 and 1.525. The main runs use 5,000 points. Extra runs use 2,000 and 10,000 points, a slow trickle of pokes, uneven wiring stiffness, and a "linear" control version of Sage that should never pass.

**PASS — only if all six hold, for all three seeds:**
1. **There is a window.** At 5,000 points, the G values that fade slowly (and are not saturated) form one unbroken run of at least one value.
2. **Below it, things die.** Every G below the window dies, including the lowest, G = 1.00.
3. **Above it, things hold.** Every G above the window holds, or is saturated.
4. **The window survives size.** A window also exists at 2,000 and at 10,000 points. Its centre moves less per doubling of size between 5,000 and 10,000 than between 2,000 and 5,000, so it is settling down rather than drifting away.
5. **Avalanches look scale-free at the window, and only there.** With slow pokes, bursts of activity fit a power law better than an exponential, and a lognormal does not fit them significantly better, over at least a factor of 100 in size. This holds inside the window but not just outside it, and almost never in shuffled copies of the data. *This test cannot tell a power law from a lognormal.*
6. **The control fails.** The "linear" version of Sage does not satisfy 1, 2, 3 and 5 together.

**FAIL** — any criterion clearly breaks, in the same way for all three seeds. For example, there is no slow-fading G at all, or activity holds somewhere below the window.

**INCONCLUSIVE** — any of:
- the seeds disagree;
- a criterion can't be evaluated (unfinished runs, impossible fits);
- the avalanche data are too thin for the test to have a fair chance (it would pass less than 80% of the time on data that really is a power law);
- the control passes 1–3 and its own avalanche test is too thin to judge.

**INVALID** — the linear control passes 1, 2, 3 and 5 for all three seeds. The measurement would then be broken, and nothing would be concluded about Sage. If it passes for only one or two seeds, the result is INCONCLUSIVE.

**If more than one of these applies:** INVALID beats FAIL, and FAIL beats INCONCLUSIVE.

**Reported but never used to decide:** the branching-ratio numbers (m_direct and m̂), counts of points that keep firing on their own, energy fade, and the size of the window (how narrow it is).

**What a PASS would not mean.** It would show that this substrate has a narrow edge between dying and sustaining activity. It says nothing about meaning, thinking or consciousness.

**Already known, and not changed for it.** In the pilot runs (seed 0, a coarser grid) there was no clean window: at 2,000 points the slow-fading values were broken up, and at 5,000 points activity went straight from dying to holding. Phase C uses different seeds and a finer grid. No rule or number was adjusted because of this.

**Cost.** About 58–69 hours of laptop time on a quiet machine, against a 150-hour budget; roughly double if another heavy job runs alongside. The author signed off on 20 October 2026.
