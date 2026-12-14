# RUNNING.md — how to run Sage

This is the whole of what you need to start, stop and check the runs. No
programming. Three commands, and a page you can open by double-clicking.

Everything below is typed into a terminal opened in the `sage` folder.

---

## The three commands

### 1. Start (or carry on where you left off)

```bash
python -m sage.runner start
```

That is the only command for running. If runs were stopped earlier, this picks
them up exactly where they were — you never have to say "resume".

Leave the window open while it works. It prints a line whenever a run starts or
finishes.

### 2. Stop

Press **Ctrl+C** in that window.

It will say *"Stopping. Waiting for each run to snapshot and exit..."* and take a
few seconds. **Wait for it to finish.** When it prints *"Stopped"*, everything is
saved.

Nothing finished is ever lost. Each run saves its full state at least every 30
minutes and at the end of every chunk of work, so the most you can lose is the
few minutes since the last save — and even that is re-run automatically next
time. A resumed run continues **exactly** as if it had never stopped, down to
the last digit.

You can close the laptop lid, restart the machine, or leave it for a week. Just
run `start` again.

### 3. Check progress

In a *different* terminal window (you can do this while runs are going):

```bash
python -m sage.runner status
```

It prints something like:

```
  runs done       : 12 of 46
  runs left       : 34
  bins done       : 74,120 of 284,000
  time spent      : 3.20 hours
  time remaining  : about 8.90 hours
  running now     : pilotA_excitable_G2.5_s0 (41%)
```

"Time remaining" is worked out from how fast it has actually been going, so it
gets more accurate as it goes. Early on it may say *"not known yet"*.

---

## The dashboard

Open this file by double-clicking it:

```
runs/dashboard.html
```

It opens in your web browser. It needs no internet and no server.

It shows:

- how many runs are done and how many are left
- which run is going now and how far through it is
- how long it has taken and roughly how long is left
- how many runs stopped early (that is normal and expected — see below)
- a live chart of firing activity for the run in progress
- a picture of the network being simulated

The page refreshes itself every 20 seconds, and the queue rewrites it every
couple of minutes. If it looks frozen, the queue is probably not running — check
the terminal window.

**The dashboard only looks. It cannot change or disturb a run.**

---

## The 3-D viewer

Open this file by double-clicking it:

```
viewer/index.html
```

Then use the file picker at the top left to open a `viz_data.json` file from
inside any finished run's folder (under `runs/`).

Drag with the mouse to rotate, scroll to zoom, right-drag to pan. Press **Play**
to watch the activity, or drag the slider to scrub through it. Points light up
when they fire.

Like the dashboard, the viewer only reads finished output. It cannot affect
anything.

---

## Things you might see, and what they mean

**"stopped early"** — expected, and a good thing. Some runs can be told apart
from the interesting ones long before they finish, and the queue stops driving
those early to save time. It is a deliberate rule, written down in advance.

**A run says "measure_failed"** — the simulation finished but the analysis
afterwards did not. The simulation output is safe. Tell Claude Code; nothing
needs re-running.

**"no queue at runs/queue.json"** — the list of runs has not been made yet. See
the next section.

**It refuses to start, mentioning a commit** — the runs that count are only
allowed to start from a saved, tidy version of the code, so that every result can
be traced back to exactly the code that produced it. Tell Claude Code and it will
sort it out.

---

## Making the list of runs (only needed once)

Before the first `start`, the list of runs has to be made:

```bash
python -m sage.runner plan --phase A
```

That builds the **pilot**: 46 short runs that find roughly where the interesting
region is. You only do this once. Running it again does nothing: runs already on
the list are left exactly as they are.

Each pilot run ends with a short stretch where the input is switched off, to see
how long the activity carries on by itself.

The big campaign after the pilot is **not** set up yet, on purpose. It cannot be
until the author has looked at the pilot and fixed the final settings.

### The second pilot (Pilot A2, 14 October 2026)

The first pilot (9 October) is finished and kept as it is. The second pilot runs
on the changed substrate (every point now has its own threshold) and is one
command:

```bash
python scripts/run_pilot_a2.py --root runs/pilotA2_2026-10-14
```

It does three things one after another, each time planning the next set of runs
from the results of the last: a coarse scan, then a fine scan where the change
happens, then five runs at the larger size. About an hour in all. Ctrl+C stops
it safely; typing the same command again carries on where it stopped. Its
dashboard is `runs/pilotA2_2026-10-14/dashboard.html`. Like the first pilot, it
never counts towards any result.

### The campaign (Phase C) — the pre-registration was signed off on 20 October 2026

These commands now work. The campaign goes in rounds, and each round is two
commands: plan, then start. Run it in daytime blocks. **Don't run other heavy
programs (such as [another project]) at the same time: that roughly doubles the campaign
time.**

Optional, once, before the first round: copy the 10,000-point numbers that were
already measured on 19 October, so the queue doesn't spend about half an hour
measuring them again (PowerShell):

```powershell
New-Item -ItemType Directory -Force runs\phaseC
Copy-Item runs\frozen_2026-10-19\reference_N10000.json, runs\frozen_2026-10-19\passive_fade_N10000.json runs\phaseC\
```

1. The main runs, plus the small-network runs:
   ```bash
   python -m sage.runner plan --phase C1 --root runs/phaseC
   python -m sage.runner plan --phase C3 --root runs/phaseC
   python -m sage.runner start --root runs/phaseC
   ```
2. When every C1 run is done, the runs that depend on where the window turned out
   to be:
   ```bash
   python -m sage.runner plan --phase C2 --root runs/phaseC
   python -m sage.runner plan --phase C4 --root runs/phaseC
   python -m sage.runner plan --phase C3MAX --root runs/phaseC
   python -m sage.runner start --root runs/phaseC
   ```
3. When those are done, type the three `plan` lines of step 2 again, then `start`.
   Each one adds a few more runs only if its range still needs widening, and says
   "planned 0 new runs" once it is complete. Repeat until all three say 0.

`status`, Ctrl+C and the dashboard work exactly as for the pilots. At the start of
each round the queue first measures a few fixed numbers for each network size.
That takes a few minutes, up to about half an hour for the 10,000-point size.

### The fine scan of 16 October 2026

One command, in the same way:

```bash
python scripts/run_finescan_2026_10_16.py --root runs/finescan_2026-10-16
```

34 runs: 21 small (2,000 points) and 13 larger (5,000 points), the larger ones
first. About 1.5 to 2.5 hours. Ctrl+C stops it safely; the same command carries
on. Dashboard: `runs/finescan_2026-10-16/dashboard.html`. Never counts towards
any result.

---

## If you want to try the machinery without committing to anything

```bash
python -m sage.runner plan --phase SMOKE
python -m sage.runner start
```

Two tiny runs, about a minute. They are marked as development runs and can never
count towards any result. Delete the `runs` folder afterwards if you like.

---

## Where things are kept

| What | Where |
|---|---|
| One folder per run | `runs/<time>_<run name>/` |
| The dashboard | `runs/dashboard.html` |
| The list of runs | `runs/queue.json` |
| Saved state for resuming | `snapshot.npz` inside each run folder |
| The recorded numbers | `series.npz` and `events.i64` inside each run folder |
| The analysis of a finished run | `measurement.json` inside each run folder |
| A description of the run's network | `structure_report.json` inside each run folder |
| The file the 3-D viewer opens | `viz_data.json` inside each run folder |

You never need to open any of these by hand. They are listed so you know nothing
is hidden.

**Stage 1's finished campaign (`runs/phaseC`)**: its run folders were moved off C: on
8 November 2026 to save space. The copies are in `<backup>\phaseC`, in
`<backup>\phaseC.zip`.
Every file was checked against the original before removal. The small files at the
top of `runs/phaseC` (the frozen settings and the verdict) were kept, because the
Stage 2a scripts read them.

---

## Two things worth knowing

**How many run at once.** Up to 3 runs go at the same time — one fewer than the
number of processor cores in this laptop, so the machine stays usable. You do not
need to set this.

**It is not fast.** These are long calculations. The pilot is hours; the campaign
after it is days. That is expected. Start it, leave it, check the dashboard when
you feel like it.
