# KAGGLE_PLAN.md — plan only (CLAUDE.md §14 K1)

> # Dropped 3 Oct 2026 — AUP risk
>
> The author dropped Kaggle on 3 October 2026 (CLAUDE.md §14.1, OQ-53), because of the Acceptable Use Policy point in §1 below. This file is kept as a record. Nothing in it was built, and nothing in it is planned.

Written 2 October 2026. **Nothing here is built.** No Kaggle account was opened, signed in to or changed, and no credentials were used. The pages below were read without logging in.

## 1. What Kaggle's terms say

Read on 2 October 2026:

- Terms of Use, effective 22 June 2025 — <https://www.kaggle.com/terms>
- Acceptable Use Policy, effective 22 June 2025 — <https://www.kaggle.com/aup>
- Notebooks documentation — <https://www.kaggle.com/docs/notebooks>

| Point | What the page says | What it means for Sage |
|---|---|---|
| **Purpose of the compute** | The Acceptable Use Policy lists, among abuses of the resources offered, "activity unrelated to ML data science" | **This is the one real risk.** Sage Stage 1 is a numerical simulation plus statistics. Whether Kaggle counts that as ML data science is not defined anywhere I could find, and is Kaggle's call. Recorded as **OQ-53** |
| Personal use | The Services are for the user's own internal, personal, non-commercial use, not on behalf of a third party | Fits, as long as the account is the author's own and the work is his own research |
| One account | A person may not have or operate more than one account | One account only. No second account to get more hours |
| Cryptomining, attacks, scraping | Forbidden | Not relevant |
| Private work | Content stored so that only the owner can view it is licensed to Kaggle only to make it available to the owner and to run the service | Private notebooks and private datasets stay private. Kaggle still holds the files on its servers |
| Kaggle's discretion | Kaggle may change usage limits, and may suspend or end an account, and decides alone whether the terms were broken | A campaign that depends on Kaggle can lose its machine without notice. Results must never exist only on Kaggle |
| Sharing an account | Not allowed | The author runs it himself |

**Technical limits (Notebooks documentation, "at time of writing"):**

- CPU session: 4 CPU cores, 30 GB of RAM, **12 hours** of execution at most.
- 20 GB of saved output per notebook version.
- An interactive session ends after 20 minutes without activity. A long job must be run with "Save & Run All", which runs the notebook from top to bottom in a fresh session and needs no browser open.
- **The CPU model can vary from one session to the next.**

I did not find, on the pages I could read, how many CPU sessions one account may run at once, or any weekly limit on CPU hours. Those two numbers decide the saving and must be read off the account's own settings page before planning around them.

## 2. Proposed method

The rules from §14 K1, and how each would be met:

| Rule | How |
|---|---|
| Each geometry is built once on the laptop and uploaded as a file | **New code needed.** Today a run rebuilds its substrate from its seed. A substrate file (points, threads, chords, contacts, line and junction tables, frozen clock) would be written once on the laptop, with a SHA-256 recorded, and uploaded as a private Kaggle dataset. A run on any machine loads the file and checks the hash; it never rebuilds |
| A run never switches machines mid-run | The run folder records the machine it started on. A snapshot from another machine is refused. If a Kaggle session ends before a run finishes, that run is restarted from scratch |
| Notebooks and data are private | Private notebook, private datasets. Nothing made public, nothing shared |
| The machine is recorded in each run folder | `provenance.json` gains: host kind (laptop / Kaggle), CPU model as the machine reports it, core count, and the versions of Python, NumPy, Numba and llvmlite actually loaded |

Other points the method needs:

- **Code version.** The repository goes up as a `git bundle` at one commit and is cloned inside the notebook, so the existing clean-commit check (§1 rule 6) works unchanged and every run folder records the same hash as a laptop run.
- **Package versions.** Kaggle's image carries its own NumPy and Numba, updated about every two weeks. The notebook must install the versions pinned in `requirements.txt`, and refuse to run if they do not match.
- **Whole runs only, within 12 hours.** At N0 = 5,000 the longest Phase C run takes about 1.2 hours on the laptop, so it fits even if Kaggle is several times slower. A run sized by the "24 hours on the laptop" rule (N_max, OQ-48) would **not** fit.
- **Results come home.** Each finished run folder is downloaded and kept on the laptop. The laptop's queue treats it as done only after checking the event log and series are complete.
- **A decision is needed on the budget.** §13 D1 counts "wall-clock hours on this laptop". Hours on Kaggle are not laptop hours. How they count is a design decision.

## 3. Will a Kaggle run give the same numbers as a laptop run?

Not necessarily bit for bit, and this should be measured, not assumed.

The kernel is compiled by Numba for the CPU it runs on. Two CPUs with different instruction sets can round a sum differently, and Kaggle's CPU can differ from session to session. The event trains are thresholded, so a last-bit difference can, rarely, move one firing and then everything after it.

That does not make a Kaggle run wrong: each run is still one valid, seeded realisation of the same substrate and pokes. It does mean:

- "identical geometry within a seed" still holds (the substrate file guarantees it);
- "resumes bitwise-identically" (§13 D1) holds only on one machine, which is why a run must never move;
- a write-up must say which machine produced which run.

## 4. Proposed speed test (after the pilot)

About 15 minutes of Kaggle time. No campaign run.

1. Upload the repository bundle and one substrate file at N0 = 2,000 (pilot seed 0) and one at N0 = 5,000 (calibration seed 999).
2. Run the same 500 bins of one pilot run — excitable, at the G nearest the crossing — with 1, 2, 3 and 4 processes at once. Record ms per bin for each, and the CPU model.
3. Compare the event log and the series of the 1-process run with the laptop's pilot run, bin for bin. Report: identical, or the first bin where they differ.
4. Do the same once more in a second session, to see whether the CPU changed and whether the numbers changed with it.
5. Read off the account's concurrent-session and weekly limits.

That gives the three numbers the saving depends on: speed per run, how many runs fit in one session, and how many sessions can run at once.

## 5. Estimated saving in Phase C wall-clock time

**This is an estimate from assumptions, not a measurement.** Nothing has been timed on Kaggle.

Laptop only, with the §14 run plan (F1–F4) and the speed measured before §14 E1–E2: Phase C without the N_max leg is about **8 to 62 wall-clock hours**, depending on the grid size, the run length and the width of the C1 window (`IMPLEMENTATION_PLAN.md` §0).

Let K be the throughput of Kaggle relative to the laptop's three workers. If both work through the queue together, the time falls by K / (1 + K).

| Assumption | K | Phase C time | Saving |
|---|---|---|---|
| One session, about half the laptop's throughput | 0.5 | 5 to 41 h | about a third |
| One session, about the laptop's throughput | 1.0 | 4 to 31 h | about a half |
| Two sessions at once, each like the laptop | 2.0 | 3 to 21 h | about two thirds |

My guess for one session is K between 0.5 and 1: four shared server cores against the laptop's three workers on four faster cores, with a kernel limited by memory speed. The speed test replaces this guess with a number.

The larger gain may not be the hours at all: **runs on Kaggle do not need the laptop to be on.** With "Save & Run All" a batch can run while the laptop is closed.

Limits on the saving:

- F4 fixes the order: all of C1 before any C2 or C4. Kaggle can help within a leg, not reorder legs.
- Every extra machine adds a download-and-check step per run.
- If Kaggle's answer to OQ-53 is no, the saving is zero.
