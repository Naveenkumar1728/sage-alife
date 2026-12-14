# Stage 1 verdict

## **FAIL**

- criterion 4 fails for every seed

Applied exactly as `PREREGISTRATION.md` §3 and §4 state, per seed, from the finished Phase C runs. Criterion 6 "fails" means the linear control satisfied criteria 1, 2, 3 and 5 — that makes the result INVALID.

| Criterion | seed 1 | seed 2 | seed 3 | all seeds |
|---|---|---|---|---|
| 1. Window | fails | holds | fails | **seeds disagree** |
| 2. Below the window: dies | cannot be evaluated | holds | cannot be evaluated | **cannot be evaluated** |
| 3. Above the window: holds | cannot be evaluated | holds | cannot be evaluated | **cannot be evaluated** |
| 4. Size (2,000 / 5,000 / 10,000) | fails | fails | fails | **fails** |
| 5. Avalanches (slow drive) | cannot be evaluated | cannot be evaluated | cannot be evaluated | **cannot be evaluated** |
| 6. Control (linear mode must fail) | holds | holds | holds | **holds** |

## Reasons, per seed

**Seed 1**
- 1. fails — no grid G whose tail fades slowly
- 2. cannot be evaluated — no window (criterion 1)
- 3. cannot be evaluated — no window (criterion 1)
- 4. fails — no window at N0 = [5000, 10000]
- 5. cannot be evaluated — no window (criterion 1)
- 6. holds — linear has no window (no grid G whose tail fades slowly)

**Seed 2**
- 1. holds — window [1.425, 1.4375, 1.45]
- 2. holds — all 8 grid G below the window die, the lowest included
- 3. holds — all 12 grid G above the window hold or are saturated
- 4. fails — no window at N0 = [10000]
- 5. cannot be evaluated — avalanche fit not possible at G = [1.4625]
- 6. holds — linear has no window (no grid G whose tail fades slowly)

**Seed 3**
- 1. fails — the slow-fade grid G are not one contiguous range: [1.4125, 1.4375]
- 2. cannot be evaluated — no window (criterion 1)
- 3. cannot be evaluated — no window (criterion 1)
- 4. fails — no window at N0 = [5000, 10000]
- 5. cannot be evaluated — no window (criterion 1)
- 6. holds — linear has no window (no grid G whose tail fades slowly)

The avalanche test cannot tell a power law from a lognormal (§14 F5).

A PASS shows only that this substrate has a narrow edge between activity dying out and sustaining itself. It shows nothing about meaning, cognition or consciousness.
