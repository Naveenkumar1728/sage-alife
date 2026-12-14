> **Stage 3: in development, no results claimed.** Nothing here is a counted run.

# Watching Sage live (Stage 3 watch window)

The watch window shows Sage's real structure, with firing lighting up, the track, the energy tank and hunger. It only reads files the runs write and can never change a run. Closing it, or never opening it, makes no difference to any life.

## Open it

1. Open **PowerShell**.
2. Type these two lines, pressing Enter after each:

   ```
   cd ~/sage-stage3
   python scripts\stage3_watch.py ..\sage-s3dev2\runs\stage3_devlives
   ```

   The last part is the folder of lives to watch. For the 19 Nov dev check it is `..\sage-s3dev2\runs\stage3_devlives`; a later run prints its own folder.
3. When it says `open http://127.0.0.1:8765`, open **Chrome or Edge** and go to **http://127.0.0.1:8765**.

Keep the PowerShell window open while you watch.

## Use it

- **Pick a life** in the first box. A running life says "(running)"; a finished one shows how it ended.
- **live (follow):** shows the newest frames as Sage runs.
- **replay:** drag the slider to any moment of the life, then press Play.
- **Drag** with the mouse to turn the sphere, **scroll** to zoom, and **right-drag** to pan.
- **threads:** turns the threads on and off.
- **H** hides or shows the controls.

What you see:

- **Left:** every point at its real place. Firing points flare white.
  - colours: input halves (pale gold), outputs (orange), body/hunger (pink), ear (teal), voice (violet), inner regions (amber).
- **Right, from the top:**
  - the track: Sage is the triangle; food is the green dot, with a ring that shrinks as its time runs out;
  - smell on each side;
  - the energy tank, with the set-point line and death at 0;
  - hunger;
  - the last move, with the left and right output counts;
  - the good/bad signal (recorded only; nothing uses it yet);
  - firing and energy over the last few hundred frames.

## Record a clip

1. Choose a **speed** and a **clip rule**:
   - first meal;
   - meal nearest the middle of the life;
   - last 60 s before death or the cap;
   - by hand: 30 s from where the slider is. This is labelled "chosen by hand".
2. Press **Record clip** and leave the window in view until it says "saved clip_NNNN".

Clips are made from the saved frames, not from the screen. They go to the `clips` folder inside the folder of lives:
- every clip has a label burned in: run, commit, "does not count", layout, bins, speed and the rule;
- a sidecar file holds the same label and a checksum of the frames it came from;
- one line goes into `clip_log.jsonl`.

Nothing is ever overwritten or deleted.

## Stop it

Press **Ctrl+C** in the PowerShell window, or just close it. The runs carry on unaffected.
