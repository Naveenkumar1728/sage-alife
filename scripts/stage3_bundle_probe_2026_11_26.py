# Stage 3: in development, no results claimed.
"""Stage 3 convergent-bundle probe (the author, 26 Nov 2026, second message). **Dev only, never
counts; never used in a life.** The hand-wired bundles, their controls, ports and a2 local calming
are dev switches named by the author for this probe; nothing here is on the whitelist.

Hypothesis (design session): the lean dies at the first hop because one nose firing is one input
among many to each neighbour; many sources converging onto the same targets should fix it.

* Ports as in the quiet probe (noses apart): the 8 points of each half-region nearest its centroid.
* Wirings (the author 26 Nov: "B0 + B3, each with its own control"), per side, mirrored:
  - B0: every nose point -> every same-side muscle point (64 threads per side).
  - B3: nose -> layer 1 -> layer 2 -> layer 3 -> muscle, each layer every point of the previous one
    (4 x 64 = 256 per side). Layer k = the 8 points nearest nose_c + k/4 (muscle_c - nose_c), on the
    same half (sign of x), not a port and not already in a layer; layers chosen in order 1, 2, 3.
  - Control for each (the author 26 Nov): every bundle thread keeps its source (the earlier layer's
    point) and gets a uniformly random target among all points that are not the source and not
    already joined to it (no duplicates, no self-loops), from a dev stream.
  - A bundle pair that already has a thread is skipped (no duplicate threads); counts reported. The
    control re-targets exactly the bundle threads that were added, so both have the same count.
* Building: the layout is built exactly as Stage 3 builds it (geometry stream, interior with the
  frozen delta, calming draw, thresholds). The extra threads are then added. Every chord that existed
  keeps its offset, every point's core stays the same chords, and contacts are found again by the
  normal rule (gap < delta between trimmed segments, increasing gap, spacing floor). New chords get
  offsets from a dev stream. So every point without a new thread keeps exactly its interior (checked);
  points with new threads get their contacts by geometry only.
* Settle (proposal accepted 26 Nov): from the dev start's per-point state (thresholds, A6 rates,
  rest, kernel stream, step, B2 state of the old threads). Waves: every line that exists unchanged in
  the wired layout (same thread, same taps, same delay) keeps the start's content and ring position;
  new or changed lines start empty. (Empty buffers everywhere would leave the hum dead: it sustains
  itself, and with energy held nothing restarts it. Checked: with no extra threads, this reproduces
  the unwired engine bit for bit.) Then in the 18 Nov life
  world (energy held, world seed layout x 1000 + 700), 50-window chunks. Settled when the whole
  network AND the points that gained threads (as a group) each have a rate within +-5% of 0.45 over
  the chunk and a mean threshold that moved < 0.5%. At least 100 windows, at most 400; not settled
  by 400 -> the probe runs anyway, labelled "not settled".
* Probe: the ports probe's clamped world (76 windows, world seed layout x 1000 + 500), locked A6
  target 0.45, smell x1 and x5, a2 on and off, from the wiring's settled state.

  python scripts/stage3_bundle_probe_2026_11_26.py run <start folder>
  python scripts/stage3_bundle_probe_2026_11_26.py report <this run folder>
"""

from __future__ import annotations

import dataclasses
import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

from sage import config as config_mod, geometry, interior, lines, mechanisms, provenance, sim, snapshot  # noqa: E402
from sage import stage3 as s3  # noqa: E402
import stage3_ceiling_probe_2026_11_24 as P  # noqa: E402
import stage3_inhibition_probe_2026_11_25 as I  # noqa: E402
import stage3_ports_probe_2026_11_25 as Q  # noqa: E402
import stage3_quiet_probe_2026_11_26 as QP  # noqa: E402

LAYOUTS = P.LAYOUTS
TARGET = 0.45
SMELL = (1, 5)
VARIANTS = ("none", "a2")
WIRINGS = ("B0", "B0c", "B3", "B3c")
N_LAYERS = {"B0": 0, "B3": 3}
K_PORT = 8
WORKERS = 3
LABEL = "Stage 3 convergent-bundle probe (development run, not counted)"
OUT = REPO / "runs" / "stage3_bundle_probe"
GUARD = OUT / "commit.json"
REPORT = REPO / "reports" / "stage3_bundle_probe_2026-11-26"
SETTLE_SEED_BASE = 700
CHUNK = 50
SETTLE_MIN, SETTLE_MAX = 100, 400
RATE_TOL, THETA_TOL = 0.05, 0.005
STATE = ("rest", "u_prev", "poked", "rng_state", "theta_now", "homeo_rate", "homeo_hits", "step")
DEV_STREAM = 261126                       # dev streams: new chord offsets and control targets
WIRING_CODE = {"B0": 0, "B0c": 1, "B3": 3, "B3c": 4}


# ---------------------------------------------------------------- wiring

def bundle_sets(geom, n_layers: int) -> dict[str, list[np.ndarray]]:
    """Per side, the ordered point sets nose, layer 1..n, muscle."""
    pt = QP.ports(geom)
    used = set(np.concatenate(list(pt.values())).tolist())
    out = {}
    for s in ("L", "R"):
        nose, muscle = pt[f"nose_{s}"], pt[f"muscle_{s}"]
        a, b = geom.points[nose].mean(0), geom.points[muscle].mean(0)
        half = geom.points[:, 0] < 0 if s == "L" else geom.points[:, 0] > 0
        sets = [nose]
        for k in range(1, n_layers + 1):
            pos = a + k / (n_layers + 1) * (b - a)
            d = np.linalg.norm(geom.points - pos, axis=1)
            ok = half & ~np.isin(np.arange(geom.n_points), list(used))
            idx = np.flatnonzero(ok)
            pick = np.sort(idx[np.argsort(d[idx], kind="stable")[:K_PORT]])
            used.update(pick.tolist())
            sets.append(pick)
        sets.append(muscle)
        out[s] = sets
    return out


def extra_threads(geom, wiring: str, seed: int) -> tuple[np.ndarray, dict]:
    """The extra (source, target) pairs of a wiring, and a record of what was skipped."""
    base = N_LAYERS[wiring.rstrip("c")]
    sets = bundle_sets(geom, base)
    existing = {(int(a), int(b)) for a, b in geom.threads}
    bundle = []
    for s in ("L", "R"):
        for src_set, tgt_set in zip(sets[s][:-1], sets[s][1:]):
            for a in src_set:
                for b in tgt_set:
                    bundle.append((int(a), int(b)))
    rec = {"wiring": wiring, "bundle_pairs": len(bundle), "sets": {s: [v.tolist() for v in sets[s]] for s in sets}}
    taken = set(existing)
    kept = []
    for a, b in bundle:
        key = (min(a, b), max(a, b))
        if key in taken:
            continue
        taken.add(key)
        kept.append((a, b))
    rec["skipped_existing"] = len(bundle) - len(kept)
    if not wiring.endswith("c"):
        pairs = kept
    else:
        # the control re-targets exactly the bundle threads that were added (same count, same sources)
        taken = set(existing)
        pairs = []
        rng = np.random.default_rng([DEV_STREAM, seed, WIRING_CODE[wiring]])
        n = geom.n_points
        for a, _ in kept:
            while True:
                b = int(rng.integers(n))
                key = (min(a, b), max(a, b))
                if b != a and key not in taken:
                    break
            taken.add(key)
            pairs.append((a, b))
    rec["added"] = len(pairs)
    return np.array(pairs, np.int64).reshape(-1, 2), rec


def build_wired(cfg, ref, seed: int, wiring: str, records=None):
    """Stage 3's layout with the wiring's extra threads; untouched points keep their interior exactly."""
    rng = np.random.default_rng(seed)
    geom = geometry.build_geometry(cfg, rng, layout=s3.mirrored_layout(cfg))
    captured = {}
    orig = interior.find_contacts

    def spy(*a, **k):
        captured["coin_state"] = a[-1].bit_generator.state
        return orig(*a, **k)

    interior.find_contacts = spy
    try:
        inter = interior.build_interior(geom, cfg, rng, delta=ref["delta"])
    finally:
        interior.find_contacts = orig
    mechanisms.draw_calming(geom, cfg, rng)
    extra, rec = extra_threads(geom, wiring, seed)

    new_threads = np.sort(extra, axis=1)
    threads = np.concatenate([geom.threads, new_threads])
    stiff = geom.region_stiffness
    new_stiff = (stiff[geom.region_id[new_threads[:, 0]]] + stiff[geom.region_id[new_threads[:, 1]]]) / 2.0
    gx = dataclasses.replace(geom, threads=threads,
                             thread_long=np.concatenate([geom.thread_long, np.zeros(len(new_threads), bool)]),
                             thread_stiffness=np.concatenate([geom.thread_stiffness, new_stiff]),
                             stats=dict(geom.stats, bundle=rec))

    # chords, as interior.build_chords orders them, with the old offsets kept
    n_t = threads.shape[0]
    host = np.concatenate([threads[:, 0], threads[:, 1]])
    other = np.concatenate([threads[:, 1], threads[:, 0]])
    t_of = np.concatenate([np.arange(n_t), np.arange(n_t)])
    e_of = np.concatenate([np.zeros(n_t, np.int64), np.ones(n_t, np.int64)])
    order = np.argsort(host, kind="stable")
    host, other, t_of, e_of = host[order], other[order], t_of[order], e_of[order]
    direction = gx.points[other] - gx.points[host]
    direction /= np.linalg.norm(direction, axis=1, keepdims=True)
    offset = np.zeros_like(direction)
    half = np.zeros(host.size)
    old = t_of < geom.n_threads
    old_chord = inter.chord_of_thread_end[t_of[old], e_of[old]]
    offset[old] = inter.chord_origin[old_chord] - geom.points[inter.chord_point[old_chord]]
    half[old] = inter.chord_half[old_chord]
    assert np.allclose(direction[old], inter.chord_dir[old_chord])
    rho_max = config_mod.require(cfg, "point_interior.rho_max")
    off_new, half_new = interior.draw_chord_offsets(direction[~old], inter.r_p, rho_max,
                                                    np.random.default_rng([DEV_STREAM, seed, 9, WIRING_CODE[wiring]]))
    offset[~old], half[~old] = off_new, half_new
    origin = gx.points[host] + offset
    cot = np.zeros((n_t, 2), np.int64)
    cot[t_of, e_of] = np.arange(host.size)
    new_index = np.empty(inter.n_chords, np.int64)
    new_index[old_chord] = np.flatnonzero(old)
    core = new_index[inter.core_chords]

    coin = np.random.default_rng()
    coin.bit_generator.state = captured["coin_state"]
    s_min = inter.s_min
    cc, cs, ccore, delta, info = interior.find_contacts(gx, host, origin, direction, half, core, cfg, inter.r_p,
                                                        s_min, ref["delta"], coin)
    ix = interior.Interior(chord_point=host, chord_thread=t_of, chord_origin=origin, chord_dir=direction,
                           chord_half=half, chord_of_thread_end=cot, core_chords=core, contact_chords=cc,
                           contact_s=cs, contact_core=ccore, r_p=inter.r_p, delta=delta, s_min=s_min,
                           stats=dict(inter.stats, **{k: v for k, v in info.items() if np.isscalar(v)}))

    # check: every point without a new thread has exactly its old contacts
    touched = np.zeros(geom.n_points, bool)
    touched[extra.ravel()] = True
    def contact_set(chords, s, thr_of, pt_of, keep):
        out = set()
        for (a, b), (sa, sb) in zip(chords, s):
            if keep[pt_of[a]]:
                ka, kb = (int(thr_of[a]), round(float(sa), 12)), (int(thr_of[b]), round(float(sb), 12))
                out.add((int(pt_of[a]),) + tuple(sorted([ka, kb])))
        return out
    before = contact_set(inter.contact_chords, inter.contact_s, inter.chord_thread, inter.chord_point, ~touched)
    after = contact_set(cc, cs, t_of, host, ~touched)
    if before != after:
        raise RuntimeError(f"wiring {wiring}: untouched points' contacts changed ({len(before ^ after)} differ)")
    per_chord = np.bincount(cc.ravel(), minlength=host.size)
    new_chords = np.flatnonzero(~old)
    rec.update({"points_touched": int(touched.sum()), "touched": np.flatnonzero(touched).tolist(),
                "contacts_before": int(inter.contact_chords.shape[0]), "contacts_after": int(cc.shape[0]),
                "new_chords": int(new_chords.size),
                "new_chords_unconnected": int(np.sum(per_chord[new_chords] == 0)),
                "untouched_interiors_identical": True})
    gx.stats["bundle"] = rec
    table = lines.build_lines(gx, ix, cfg, frozen=ref)
    base_table = lines.build_lines(geom, inter, cfg, frozen=ref)
    old_l, new_l = line_map(geom, inter, base_table, gx, ix, table)
    rec["lines_kept"] = int(old_l.size)
    rec["lines_base"] = int(base_table.n_lines)
    rec["lines_wired"] = int(table.n_lines)
    engine = sim.build_sim(gx, table, cfg, poke_seed=seed + s3._POKE_SEED_OFFSET, r_poke=0.0,
                           calming_records=records)
    if engine.lam_step != 0.0:
        raise sim.SimError("the kernel's own pokes must be off")
    engine.bundle = rec
    engine.line_map = (old_l, new_l, base_table.line_start, base_table.line_delay)
    return engine


def _piece_keys(geom, inter) -> list[tuple]:
    """(thread, path coordinate of both taps) for every piece, in build_lines' order."""
    on_chord: list[list] = [[] for _ in range(inter.n_chords)]
    for k in range(inter.n_contacts):
        ci, cj = inter.contact_chords[k]
        on_chord[int(ci)].append((float(inter.contact_s[k, 0]), k))
        on_chord[int(cj)].append((float(inter.contact_s[k, 1]), k))
    entry = inter.chord_origin + inter.chord_half[:, None] * inter.chord_dir
    keys = []
    for e in range(geom.n_threads):
        a, b = int(inter.chord_of_thread_end[e, 0]), int(inter.chord_of_thread_end[e, 1])
        cross = float(np.linalg.norm(entry[a] - entry[b]))
        _, _, coords, _ = lines._thread_taps(a, b, inter.chord_half, cross, on_chord)
        for i in range(len(coords) - 1):
            keys.append((e, round(coords[i], 11), round(coords[i + 1], 11)))
    return keys


def line_map(geom, inter, t0, gx, ix, t1) -> tuple[np.ndarray, np.ndarray]:
    """Lines of the unwired table that exist unchanged in the wired one (same thread, same taps,
    same delay): their wave content and ring position carry over; every other line starts empty."""
    def first_lines(t):
        per = np.where(t.piece_collapsed, 1, 2)
        return np.concatenate([[0], np.cumsum(per)[:-1]]), per
    k0, k1 = _piece_keys(geom, inter), _piece_keys(gx, ix)
    assert len(k0) == t0.n_pieces and len(k1) == t1.n_pieces
    f0, n0 = first_lines(t0)
    f1, n1 = first_lines(t1)
    where = {k: p for p, k in enumerate(k1)}
    old, new = [], []
    for p, k in enumerate(k0):
        q = where.get(k)
        if q is None or n0[p] != n1[q]:
            continue
        for d in range(n0[p]):
            lo, ln = f0[p] + d, f1[q] + d
            if t0.line_delay[lo] == t1.line_delay[ln]:
                old.append(lo)
                new.append(ln)
    return np.array(old, np.int64), np.array(new, np.int64)


def carry_waves(engine, path: Path) -> None:
    """Copy the unwired snapshot's waves into every kept line (content and ring position)."""
    old_l, new_l, old_start, old_delay = engine.line_map
    t = engine.lines
    with np.load(path) as z:
        buf, pos = z["buf"], z["line_pos"]
    for o, n in zip(old_l, new_l):
        d = int(old_delay[o])
        t.buf[t.line_start[n]: t.line_start[n] + d] = buf[old_start[o]: old_start[o] + d]
        t.line_pos[n] = t.line_start[n] + (pos[o] - old_start[o])


def wdir(seed: int, wiring: str) -> Path:
    return OUT / f"layout{seed}" / wiring


def load_state(engine, path: Path, names=STATE) -> None:
    """B2's per-thread state: the original threads come first in the wired layout, so they take the
    snapshot's values and the new threads keep the engine's fresh (built) value."""
    snapshot.transplant_state(path, engine, names)
    with np.load(path) as z:
        tr = z["tire_r"]
        engine.tire_r[..., : tr.shape[-1]] = tr
        engine.scale_rest[...] = z["scale_rest"]


# ---------------------------------------------------------------- jobs

def reach_job(seed: int, wiring: str) -> str:
    f = wdir(seed, wiring) / "reach_records.npz"
    if f.is_file():
        return f"{seed} {wiring} reach already done"
    t0 = time.perf_counter()
    cfg, ref = QP.config_for(TARGET, True)
    engine = build_wired(cfg, ref, seed, wiring)
    amp = float(config_mod.require(cfg, "calming.reach_amplitude"))
    gain = float(config_mod.require(cfg, "firing.G"))
    rec = mechanisms.reach_records(engine.geom, engine.lines, cfg, mechanisms.calming_points(engine.geom),
                                   floor=amp / gain)
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_suffix(".tmp.npz")
    np.savez(tmp, *rec)
    tmp.replace(f)
    return f"{seed} {wiring} reach records: {time.perf_counter() - t0:.0f} s"


def load_records(seed: int, wiring: str):
    with np.load(wdir(seed, wiring) / "reach_records.npz") as z:
        return tuple(z[f"arr_{i}"] for i in range(len(z.files)))


def _run_windows(engine, world, n_w: int, counts: np.ndarray) -> None:
    """``n_w`` life-world windows (energy held), per point firings added to ``counts``."""
    W = world.p.window_bins
    names = engine.geom.region_names
    region_of = engine.geom.region_id.astype(np.int64)
    out_l, out_r = names.index("output_L"), names.index("output_R")
    ev = s3._events(engine.geom.n_points, engine.lines.bin_steps)
    for _ in range(n_w):
        lr = np.zeros(2, np.int64)
        for _j in range(W):
            reg, _, _ = s3.advance_bin(engine, world, ev, region_of, len(names), None, counts)
            lr += (reg[out_l], reg[out_r])
            b = engine.step // engine.lines.bin_steps
            world.apply_damage(b)
        world.end_window(int(lr[0]), int(lr[1]))


def settle_job(seed: int, wiring: str) -> str:
    f = wdir(seed, wiring) / "settle"
    if (f / "settled.npz").is_file():
        return f"{seed} {wiring} settle already done"
    f.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    cfg, ref = QP.config_for(TARGET, False)
    engine = build_wired(cfg, ref, seed, wiring)
    touched = np.array(engine.bundle["touched"], np.int64)
    params = s3.WorldParams(mode="life", window_bins=s3.window_bins(engine), energy_counted=False)
    log_f = f / "chunks.json"
    chunks = json.loads(log_f.read_text()) if log_f.is_file() else []
    if chunks:
        load_state(engine, f / "chunk_state.npz", STATE + ("buf", "line_pos"))
        st = json.loads((f / "chunk_world.json").read_text())
        world = s3.World(engine, params, seed=seed * 1000 + SETTLE_SEED_BASE, state=s3.WorldState(**st))
        world.sync()
    else:
        load_state(engine, OUT / f"layout{seed}" / "start" / "start.npz")
        carry_waves(engine, OUT / f"layout{seed}" / "start" / "start.npz")
        world = s3.World(engine, params, seed=seed * 1000 + SETTLE_SEED_BASE)
    tu = CHUNK * params.window_bins * s3.bin_tu(engine)
    n = engine.geom.n_points
    done = sum(c["windows"] for c in chunks)
    status = "settled" if chunks and chunks[-1]["settled"] else "not settled"
    counts = np.zeros(n, np.int64)
    while status != "settled" and done < SETTLE_MAX:
        th0, g0 = float(engine.theta_now.mean()), float(engine.theta_now[touched].mean())
        counts[:] = 0
        _run_windows(engine, world, CHUNK, counts)
        th1, g1 = float(engine.theta_now.mean()), float(engine.theta_now[touched].mean())
        rate = float(counts.sum()) / (n * tu)
        grate = float(counts[touched].sum()) / (touched.size * tu)
        done += CHUNK
        ok = (abs(rate / TARGET - 1) <= RATE_TOL and abs(th1 / th0 - 1) < THETA_TOL
              and abs(grate / TARGET - 1) <= RATE_TOL and abs(g1 / g0 - 1) < THETA_TOL and done >= SETTLE_MIN)
        chunks.append({"windows": CHUNK, "done": done, "rate": rate, "rate_over_target": rate / TARGET,
                       "theta_change": th1 / th0 - 1, "group_rate": grate, "group_rate_over_target": grate / TARGET,
                       "group_theta_change": g1 / g0 - 1, "group_theta_mean": g1, "theta_mean": th1,
                       "rest_fraction_end": float((engine.rest > 0).mean()), "settled": bool(ok)})
        snapshot.save_snapshot(f / "chunk_state.npz", engine, {"layout": seed, "wiring": wiring, "windows": done})
        (f / "chunk_world.json").write_text(json.dumps(dataclasses.asdict(world.state())))
        log_f.write_text(json.dumps(chunks, indent=1))
        status = "settled" if ok else status
    snapshot.save_snapshot(f / "settled.npz", engine, {"layout": seed, "wiring": wiring, "windows": done,
                                                       "status": status})
    (f / "summary.json").write_text(json.dumps({"label": LABEL, "layout": seed, "wiring": wiring, "status": status,
                                                "windows": done, "world_seed": seed * 1000 + SETTLE_SEED_BASE,
                                                "bundle": {k: v for k, v in engine.bundle.items() if k != "touched"},
                                                "rule": {"chunk": CHUNK, "min": SETTLE_MIN, "max": SETTLE_MAX,
                                                         "rate_tol": RATE_TOL, "theta_tol": THETA_TOL,
                                                         "group": "points that gained threads"},
                                                "seconds_last_session": time.perf_counter() - t0}, indent=1))
    return f"{seed} {wiring} settle: {status} after {done} windows, {time.perf_counter() - t0:.0f} s"


def probe_job(seed: int, wiring: str, variant: str, smell: int, n_windows: int | None = None,
              out: Path | None = None) -> str:
    out = out or wdir(seed, wiring) / f"{variant}_x{smell}"
    if (out / "result.npz").is_file():
        return f"{seed} {wiring} {variant} x{smell} already done"
    t0 = time.perf_counter()
    s3.SMELL_MAX = 20.0 * smell
    cfg, ref = QP.config_for(TARGET, variant == "a2")
    engine = build_wired(cfg, ref, seed, wiring, load_records(seed, wiring) if variant == "a2" else None)
    info = dict(engine.mech_settings.get("calming", {}))
    if variant == "a2":
        info.update(I.localise(engine))
    start = wdir(seed, wiring) / "settle" / "settled.npz"
    load_state(engine, start, STATE + ("buf", "line_pos"))
    pt = QP.ports(engine.geom)
    n_w = n_windows or P.N_WINDOWS
    W = s3.window_bins(engine)
    world = s3.World(engine, s3.WorldParams(mode="clamped", window_bins=W, energy_counted=False, gap_windows=1),
                     seed=seed * 1000 + P.WORLD_SEED_BASE)
    world.s.gap = P.BASELINE_WINDOWS
    world.sets["L"], world.sets["R"] = pt["nose_L"], pt["nose_R"]
    names = engine.geom.region_names
    region_of = engine.geom.region_id.astype(np.int64)
    ev = s3._events(engine.geom.n_points, engine.lines.bin_steps)
    counts = np.zeros((n_w, engine.geom.n_points), np.int32)
    side = np.zeros(n_w, np.int8)
    dist = np.zeros(n_w, np.int8)
    smell_pokes = np.zeros(n_w, np.int64)
    resting = np.zeros(n_w * W, np.float32)
    pc = np.zeros(engine.geom.n_points, np.int64)
    for w in range(n_w):
        side[w], dist[w] = world.food_side(), world.distance()
        pc[:] = 0
        for j in range(W):
            _, _, pokes = s3.advance_bin(engine, world, ev, region_of, len(names), None, pc)
            smell_pokes[w] += pokes["L"] + pokes["R"]
            resting[w * W + j] = (engine.rest > 0).mean()
        counts[w] = pc
        world.end_window(int(pc[pt["muscle_L"]].sum()), int(pc[pt["muscle_R"]].sum()))
    out.mkdir(parents=True, exist_ok=True)
    sets = engine.bundle["sets"]
    np.savez_compressed(out / "result.npz", counts=counts, side=side, dist=dist, smell_pokes=smell_pokes,
                        resting=resting, theta_mean=float(engine.theta_now.mean()), theta=engine.theta_now,
                        x=engine.geom.points[:, 0], points=engine.geom.points, region_id=engine.geom.region_id,
                        threads=engine.geom.threads, n_base_threads=engine.geom.n_threads - engine.bundle["added"],
                        **pt, **{f"set{k}_{s}": np.array(sets[s][k]) for s in sets for k in range(len(sets[s]))})
    (out / "config.json").write_text(json.dumps({"label": LABEL, "layout": seed, "wiring": wiring, "variant": variant,
                                                 "smell": smell, "smell_max": s3.SMELL_MAX, "window_bins": W,
                                                 "n_windows": n_w, "k_port": K_PORT, "calming": info,
                                                 "start": str(start), "n_sets": len(sets["L"]),
                                                 "bundle": {k: v for k, v in engine.bundle.items() if k not in ("touched", "sets")},
                                                 "region_names": list(names), "bin_tu": s3.bin_tu(engine),
                                                 "seconds": time.perf_counter() - t0}, indent=1, default=float))
    return f"{seed} {wiring} {variant} x{smell}: {time.perf_counter() - t0:.0f} s"


def _job(a):
    kind, *rest = a
    return {"reach": reach_job, "settle": settle_job, "probe": probe_job}[kind](*rest)


def run(src: Path) -> None:
    guard()
    P.OUT = OUT
    P.prepare(Path(src))
    first = [("settle", s, w) for w in WIRINGS for s in LAYOUTS] + [("reach", s, w) for w in WIRINGS for s in LAYOUTS]
    probes = [("probe", s, w, v, sm) for w in WIRINGS for v in VARIANTS for sm in SMELL for s in LAYOUTS]
    with mp.get_context("spawn").Pool(WORKERS) as pool:
        for msg in pool.imap_unordered(_job, first):
            print(time.strftime("%H:%M:%S"), msg, flush=True)
        for msg in pool.imap_unordered(_job, probes):
            print(time.strftime("%H:%M:%S"), msg, flush=True)
    print("all bundle probe runs done")


def guard() -> None:
    info = provenance.git_info(REPO)
    if not info["complete"] or info["dirty"]:
        raise SystemExit(f"refusing to run: the tree is not clean ({'; '.join(info['notes'])})")
    OUT.mkdir(parents=True, exist_ok=True)
    if GUARD.is_file():
        if json.loads(GUARD.read_text())["commit"] != info["commit"]:
            raise SystemExit("refusing to resume under different code")
    else:
        GUARD.write_text(json.dumps({"commit": info["commit"]}))


# ---------------------------------------------------------------- report

def set_names(n_sets: int) -> list[str]:
    return ["nose"] + [f"layer {k}" for k in range(1, n_sets - 1)] + ["muscle"]


def run_result(f: Path) -> dict:
    cj = json.loads((f / "config.json").read_text())
    with np.load(f / "result.npz") as zf:
        z = {k: zf[k] for k in zf.files}
    base = dict(z)
    base["threads"] = z["threads"][: int(z["n_base_threads"])]      # hop layers on the original threads
    r = Q.leans(base, cj["region_names"])
    side = z["side"].astype(int)
    r["sets"] = {}
    for k, nm in enumerate(set_names(cj["n_sets"])):
        lean, se = Q._lean(z["counts"], z[f"set{k}_R"], z[f"set{k}_L"], side)
        both = np.concatenate([z[f"set{k}_L"], z[f"set{k}_R"]])
        r["sets"][nm] = {"lean": lean, "se": se,
                         "firings_per_point_window": float(z["counts"][:, both].mean()),
                         "theta_mean": float(z["theta"][both].mean())}
    tu = cj["window_bins"] * cj["bin_tu"]
    r["rate_per_point_tu"] = r["firings_per_window"] / (z["x"].size * tu)
    r["resting_fraction"] = float(z["resting"].mean())
    r["bundle"] = cj["bundle"]
    return r


def report(this: Path) -> None:
    res = {"label": LABEL, "data": str(this), "settles": {}, "runs": {}, "pooled": {}}
    for seed in LAYOUTS:
        for w in WIRINGS:
            f = this / f"layout{seed}" / w / "settle"
            res["settles"][f"{seed}_{w}"] = {"summary": json.loads((f / "summary.json").read_text()),
                                             "chunks": json.loads((f / "chunks.json").read_text())}
    for w in WIRINGS:
        for v in VARIANTS:
            for sm in SMELL:
                rr = [run_result(this / f"layout{s}" / w / f"{v}_x{sm}") for s in LAYOUTS]
                for s, r in zip(LAYOUTS, rr):
                    res["runs"][f"{s}_{w}_{v}_x{sm}"] = r
                k = f"{w}_{v}_x{sm}"
                pool = lambda get: {"lean": float(np.mean([get(r)["lean"] for r in rr])),  # noqa: E731
                                    "se": float(np.sqrt(np.sum([get(r)["se"] ** 2 for r in rr])) / len(rr)),
                                    "per_layout": [round(get(r)["lean"], 4) for r in rr]}
                p = {nm: pool(lambda r, nm=nm: r[nm]) for nm in Q.LAYER_NAMES + ["output regions"]}
                p["sets"] = {nm: dict(pool(lambda r, nm=nm: r["sets"][nm]),
                                      firings_per_point_window=float(np.mean([r["sets"][nm]["firings_per_point_window"] for r in rr])),
                                      theta_mean=float(np.mean([r["sets"][nm]["theta_mean"] for r in rr])))
                             for nm in rr[0]["sets"]}
                for f_ in ("move_toward", "move_tie", "smell_share_of_nose_firing", "nose_firings_per_point_window",
                           "firings_per_window", "rate_per_point_tu", "resting_fraction"):
                    p[f_] = float(np.mean([r[f_] for r in rr]))
                res["pooled"][k] = p
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "summary.json").write_text(json.dumps(res, indent=1, default=float))
    figure(res["pooled"])
    for k, v in res["settles"].items():
        b = v["summary"]["bundle"]
        print(k, v["summary"]["status"], v["summary"]["windows"], f"added={b['added']} skipped={b['skipped_existing']}",
              f"touched={b['points_touched']} newchords_unconn={b['new_chords_unconnected']}/{b['new_chords']}",
              [(c["done"], round(c["rate_over_target"], 2), round(c["group_rate_over_target"], 2),
                round(100 * c["group_theta_change"], 1)) for c in v["chunks"]])
    for k, v in res["pooled"].items():
        print(k, " ".join(f"{nm}={s['lean']:+.4f}({s['lean'] / max(s['se'], 1e-12):.1f})[{s['firings_per_point_window']:.1f}]"
                          for nm, s in v["sets"].items()),
              "| hops:", " ".join(f"{nm}={v[nm]['lean']:+.4f}" for nm in Q.LAYER_NAMES[1:6]),
              f"| out={v['output regions']['lean']:+.4f}({v['output regions']['lean'] / v['output regions']['se']:.1f})",
              f"toward={v['move_toward']:.3f} tie={v['move_tie']:.3f} fire/win={v['firings_per_window']:.0f}",
              f"rest={v['resting_fraction']:.3f}")


def figure(pooled: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    colors = {"B0": "#0b3d7a", "B0c": "#9ec5ef", "B3": "#b3541e", "B3c": "#f2b58a"}
    fig, axes = plt.subplots(2, 2, figsize=(8.0, 6.0), sharey=True)
    for r, v in enumerate(VARIANTS):
        for c, sm in enumerate(SMELL):
            ax = axes[r, c]
            for w in WIRINGS:
                s = pooled[f"{w}_{v}_x{sm}"]["sets"]
                nm = list(s)
                xs = np.linspace(0, 4, len(nm))
                ax.errorbar(xs, [s[n]["lean"] for n in nm], yerr=[1.96 * s[n]["se"] for n in nm], marker="o",
                            ms=3, lw=1.2, capsize=2, color=colors[w],
                            label={"B0": "B0 direct", "B0c": "B0 control", "B3": "B3 three layers",
                                   "B3c": "B3 control"}[w])
            ax.axhline(0, color=QP.INK2, lw=0.6)
            ax.set_xticks([0, 1, 2, 3, 4], ["nose", "layer 1", "layer 2", "layer 3", "muscle"], fontsize=7)
            ax.set_title(f"{'no calming' if v == 'none' else 'a2 local calming'}, smell x{sm}", fontsize=8)
            ax.tick_params(labelsize=7)
            if c == 0:
                ax.set_ylabel("lean toward the food side", fontsize=8)
            if r == 0 and c == 0:
                ax.legend(fontsize=7, frameon=False)
    fig.suptitle("development run, not counted", fontsize=7, color=QP.INK2)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(REPORT / f"fig1_lean_by_layer.{ext}", dpi=150)


def smoke(start: Path) -> None:
    """Dev checks on layout 101: with no extra threads the wired build reproduces the unwired engine
    bit for bit (waves, then 50 bins of stepping); then every wiring builds."""
    global extra_threads
    cfg, ref = QP.config_for(TARGET, False)
    keep = extra_threads
    extra_threads = lambda g, w, s: (np.zeros((0, 2), np.int64),  # noqa: E731
                                     {"wiring": "empty", "added": 0, "skipped_existing": 0, "sets": {}})
    try:
        e1 = build_wired(cfg, ref, 101, "B0")
    finally:
        extra_threads = keep
    load_state(e1, start)
    carry_waves(e1, start)
    e0 = QP.build(cfg, ref, 101)
    QP.load_state(e0, start)
    ev0, ev1 = s3._events(e0.geom.n_points, e0.lines.bin_steps), s3._events(e1.geom.n_points, e1.lines.bin_steps)
    k0, _ = e0.advance(50 * e0.lines.bin_steps, ev0)
    k1, _ = e1.advance(50 * e1.lines.bin_steps, ev1)
    same = k0 == k1 and np.array_equal(e0.lines.buf, e1.lines.buf) and np.array_equal(e0.theta_now, e1.theta_now)
    print("identity check:", "bit for bit" if same else "FAILED", k0, k1)
    if not same:
        raise SystemExit(1)
    for w in WIRINGS:
        t = time.perf_counter()
        e = build_wired(cfg, ref, 101, w)
        b = e.bundle
        print(w, "added", b["added"], "skipped", b["skipped_existing"], "touched", b["points_touched"],
              "contacts", b["contacts_before"], "->", b["contacts_after"], "new chords unconnected",
              b["new_chords_unconnected"], "/", b["new_chords"], f"{time.perf_counter() - t:.1f} s")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "run":
        run(Path(sys.argv[2]))
    elif cmd == "report":
        report(Path(sys.argv[2]))
    elif cmd == "smoke":
        smoke(Path(sys.argv[2]))
    else:
        raise SystemExit(f"unknown command {cmd}")
