# Sage

**Not programmed to live. Threads and waves, never told what to do. Built to find out if it can.**

Sage is an experiment: a virtual network of "neural points" joined by threads, inside a sphere. Something pokes it, vibrations travel along the threads, and activity comes out the other side. No rule says what it should do. Whatever it does has to come from its structure and its physics.

There is **no language model** anywhere in it, **no natural-language interface**, and **nothing scripted**. Its output is numbers.

> Status (December 2026): Stage 1 and Stage 2a both finished with an honest **FAIL** on their pre-registered tests. Stage 3 (a tiny world with food and hunger) is **in development, no results claimed**.

---

## The idea in one picture

- **Threads** are straight strings. A wave travels along a thread, taking time to arrive and fading as it goes.
- **Neural points** exist wherever threads touch. In every point, at least three threads touch each other. Where threads meet, a wave splits between them, and part of it bounces back into the thread that sent it. Sending changes the sender.
- **Firing:** if the vibration at a point gets strong enough, the point fires. It strikes all its threads, then rests briefly.
- **Regions:** one region at the top receives input, and two at the bottom (left and right) are outputs. Six inner regions have no assigned job.

Everything Sage does must emerge from these pieces. The only built-in elements are on a short, written whitelist, and anything else is forbidden.

## The goal, and what each stage tests

The long-term hope is a system that comes to notice that some changes happen *because of itself*. That is far off, and nothing here claims it. Each stage has a narrow test that can fail:

| Stage | Question | Status |
|---|---|---|
| 1 | Can structure and physics alone hold activity at the edge between dying out and exploding (criticality)? | **Done: FAIL** |
| 2a | With each point steadying its own firing rate, does the network keep its background activity alive on its own? | **Done: FAIL** (activity held on its own, but different starts didn't settle to the same state) |
| 3 | Given a tiny world and a hunger-like drive, does Sage act, unprompted, in ways that keep itself alive? | **In development, no results claimed.** World, energy, hunger and learning are built; the food signal does not yet reach the outputs |
| 4 | Can it hear and make sounds, and link a sound to a consequence? | Planned |

## Honesty rules

- **Tests are pre-registered.** The pass/fail rules are written down and frozen *before* any counted run. They are never changed after seeing results.
- **Failures are reported plainly.** Stage 1 and Stage 2a failed, and say so.
- **Criticality is necessary, not sufficient.** A sandpile reaches criticality and is not conscious. Passing a test proves only what that test measures. It says nothing about meaning, understanding or consciousness.
- **Sage is not a brain.** Brain words (neurons, inhibition, fatigue) are used as loose inspiration, not as claims of equivalence.

## Stage 1 in brief

A 3D ball of 2,000–10,000 points with small-world wiring (mostly short connections plus a few long shortcuts), lossless wave physics at every junction, per-point random firing thresholds, and random pokes into the input region. The question was whether a narrow range of firing strength exists where activity neither dies out nor saturates.

**Result: FAIL.** Structure and physics alone did not hold that edge. The full verdict, the pre-registration and every rule change (with dates and reasons) are in the repo.

## Demo

A 2-minute video made from real saved runs, unedited. Download or clone the repository, then open `demo/index.html` in Chrome or Edge by double-click. It plays offline, with chapters and a plain note of what each part shows and does not show. (GitHub shows the page as code, so it has to be opened from your own copy.) The video alone is https://github.com/user-attachments/assets/c00794a4-ed8c-43b3-99ba-7c559da8970d.

## Install

You need Python 3.11 or newer. It was tested with Python 3.12.10 on Windows 11, with these versions (pinned in [`requirements.txt`](requirements.txt)):

`numpy==2.4.1`, `scipy==1.18.1`, `numba==0.67.0`, `llvmlite==0.49.0`, `mrestimator==0.2.0`, `powerlaw==2.0.0`, `pytest==9.1.1`, `matplotlib==3.11.2`

From the repository folder:

```
python -m pip install -r requirements.txt
python -m pytest
```

The full test suite can take around 20 minutes on a laptop.

## Running it

**See the network in the 3D viewer.** Run data is not in this repository, so first make a tiny practice run (it never counts as a result):

```
python -m sage.runner plan --phase smoke --dev --root runs/smoke
python -m sage.runner start --dev --root runs/smoke
```

Then open `viewer/index.html` in Chrome or Edge by double-click, and use its file picker to open a `viz_data.json` from one of the run folders inside `runs/smoke`. Drag to turn, scroll to zoom, press **Play** to watch points fire. It works offline.

One finished run is enough. If both practice runs show as `failed` (on Windows a file can be briefly locked by another program), delete the `runs/smoke` folder and repeat the two commands.

**Longer runs.** [`RUNNING.md`](RUNNING.md) explains in plain English how to start, stop (Ctrl+C is safe) and check progress. While runs go, `dashboard.html` in the run folder's root refreshes itself; open it by double-click.

Runs are seeded and resume exactly where they stopped. Counted runs refuse to start if the code has uncommitted changes.

## Repository layout

```
sage/        simulation code (geometry, point interiors, junctions, step kernel, measurement, later-stage mechanisms)
scripts/     run, analysis and report scripts, dated by the day they were written
configs/     the baseline parameters (baseline.toml)
tests/       automated tests (pytest)
viewer/      offline 3D viewer (index.html) and the Stage 3 watch page (viewer/stage3/)
demo/        the demo page and video
reports/     verdicts, reports, figures and their data
runs/        only the small frozen reference files the code and tests read; your own runs go here
*.md         specs, pre-registration, rule books, open questions and their answers
```

**Stage 3 files are in development, no results claimed.** These are `sage/stage3.py`, `scripts/stage3_*`, `viewer/stage3/`, `STAGE3_*.md`, `reports/STAGE3_*` and `reports/stage3_*`.

The working documents are published as they were written, except that personal and machine details were removed. Commit codes in them refer to the private development history, which is not published here.

## Paper

Paper v1 (Zenodo DOI to follow).

## Status of the work

This is a solo, self-directed project, built in stages with AI coding assistance for implementation. Every design decision, and every judgement on results, is the author's.

## Author

Naveen Kumar Palani

## License

MIT. See [`LICENSE`](LICENSE).
