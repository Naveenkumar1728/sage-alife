"""Forced-start diagnostic of 19 October 2026 (§15.2 T2 validation; report only).

    python scripts/forced_start_diagnostic_2026_10_19.py N0 G

For one finished run (seed 0): the observed pacemakers (§15.1 P3) are each, and then
together, made the only excitable points with every other point passive; they are
forced to fire whenever their rest period allows for one passive fade time, then
released at their own thresholds and watched for 200 bins. A point "sustains" if it
fires at least at the P3 rate (100 per 1,000 bins). The same is done for the lone
pacemakers the single-strike own-echo test predicts but the run did not show
(false alarms). Output: one JSON line. Results are in
reports/forced_start_2026-10-19.jsonl.
"""
import json, sys, numpy as np
from pathlib import Path
REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
from sage import runner, config, sim, measure, echo
cfg = config.load("configs/baseline.toml")
n0 = int(sys.argv[1]); G = float(sys.argv[2])
root = Path("runs/finescan_2026-10-16") if G >= (1.5 if n0 == 2000 else 1.3) else Path("runs/pilotA2_2026-10-14")
spec = [s for s in runner.load_queue(root) if s.n0 == n0 and abs(s.gain - G) < 1e-9 and s.mode == "excitable"][0]
rc = runner._run_config(cfg, spec); frozen = runner.get_reference_constants(root, cfg, n0)
geom, _, table = runner.build_substrate(rc, spec, frozen)
lay = runner.get_layout(Path("runs/layout_cache_2026-10-18"), cfg, spec, frozen)
warm = int(lay["fast_bins"]); watch = 200
f = Path(spec.folder); dr = int(runner.read_status(f)["driven_limit"])
ev0 = runner.read_events(f); b = ev0[:, 1] // table.bin_steps
obs = sorted(measure.pacemakers(ev0[b >= dr, 0], n0, 100).tolist())
lone_pred = set(echo.lone_pacemakers(lay["echo"], geom.point_theta, G, 1.0).tolist())
eng = sim.build_sim(geom, table, rc, poke_seed=1, r_poke=0.0)
cap = 4 * n0
ev = (np.zeros(cap, np.int64), np.zeros(cap, np.int64), np.zeros(cap, np.int8))

def forced(points, warm_bins, watch_bins):
    table.buf[:] = 0; eng.rest[:] = 0; eng.u[:] = 0; eng.u_prev[:] = 0; eng.poked[:] = 0
    eng.point_theta = np.full(n0, np.inf)
    eng.point_theta[list(points)] = -1.0          # fire whenever the rest period allows
    eng.advance(warm_bins * table.bin_steps, ev)
    eng.point_theta[list(points)] = geom.point_theta[list(points)]
    counts = {p: 0 for p in points}
    done = 0; total = watch_bins * table.bin_steps
    while done < total:
        step = min(table.bin_steps * 10, total - done)
        n, _ = eng.advance(step, ev); done += step
        for p in ev[0][:n]:
            counts[int(p)] += 1
    return counts

rate = 100 / 1000  # P3: at least 100 firings per 1,000 tail bins
need = int(np.ceil(rate * watch))
alone = {p: forced([p], warm, watch)[p] for p in obs[:40]}
sustain_alone = [p for p, c in alone.items() if c >= need]
together = forced(obs[:300], warm, watch) if len(obs) <= 300 else {}
sustain_together = [p for p, c in together.items() if c >= need]
# forced start for the predicted lone pacemakers that were NOT observed (false alarms)
fa = sorted(lone_pred - set(obs))
fa_forced = {p: forced([p], warm, watch)[p] for p in fa[:20]}
print(json.dumps({"N0": n0, "G": G, "warm_bins": warm, "watch_bins": watch, "need": need,
                  "observed": len(obs), "tested_alone": len(alone),
                  "sustain_alone_forced": len(sustain_alone),
                  "sustain_together_forced": f"{len(sustain_together)} of {len(together)}",
                  "single_strike_predicted": len(lone_pred), "false_alarms": len(fa),
                  "false_alarms_sustaining_forced": sum(c >= need for c in fa_forced.values())}))
