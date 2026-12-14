# Stage 3: in development, no results claimed.
"""Stage 3 (STAGE3_SPEC_DRAFT.md, DRAFT, not locked): the mirrored layout, the track world,
the energy tank and the per-side / per-region recording.

**Dev only.** Nothing here is counted until the author locks the Stage 3 rules. The numbers
decided on 18 Nov 2026 are marked "decided"; every other number is marked "dev value" and
is the draft's recommended option, used only for the dev checks (STAGE3_SPEC_DRAFT.md §3.24).

The physics is Stage 2a's, locked (A6 + B2, ``sage.stage2a_lock``), at G 1.45 (decided). The
kernel is not changed: the world switches the kernel's own random pokes off
(``lam_step = 0``) and instead raises the ``poked`` flag of the points it pokes, before the
step in which the poke is due, exactly as the kernel would.

Energy (decided 18 Nov, STAGE3_SPEC_DRAFT.md §3.21): one number outside the network. Only
eating adds energy (all at once). Firing (scaled by all points / living points) and moving
cost it; pokes and smell add none. Sage senses it only through hunger pokes into the body
region, which rise as energy falls below the drifting set-point. The good/bad signal is the
energy change per move window minus its own recent average (change-based, decided 19 Nov);
its average starts at the resting drain measured during settling, moves included (decided
19 Nov). It goes only to the thread changes (path valence, below), never to an input.

Decided 19 Nov: a move goes to the output side that fired more in the window; an exact tie
is staying still (free). Sage uses all its energy and dies at zero (never revived). Points
dying in the final stretch of the reserve is decided in principle, but where that stretch
starts is open, so point death is not built here (every point lives until Sage dies).

Learning, path valence (dev build, 19 Nov; STAGE3_SPEC_DRAFT.md §3.30). Every number is a dev
value (the recommended option), not decided. Each thread keeps a fading trace of its own
activity above its own recent average (relative: the background hum gives no credit). At
each window end the broadcast good/bad signal changes each thread's strength in proportion
to its trace; strengths stay inside fixed bounds. A thread's strength multiplies the strikes
sent down it, on top of B2's tiredness. With learning off nothing changes (every strength
stays 1, bit for bit the old physics); the trace and credit can still be computed, and
recorded, because they only read the firing.

Watch-only frames (STAGE3_SPEC_DRAFT.md §3.23): ``drive`` can write a small frame every
FRAME_BINS bins to a JSON-lines file. It only reads Sage and the world and never consumes a
random draw, so a life with frames equals the same life without them, bit for bit.
"""

from __future__ import annotations

import base64
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
from scipy.spatial import cKDTree

from . import config as config_mod
from . import geometry, interior, lines, mechanisms, runner, sim, snapshot, stage2a_lock

# ---------------------------------------------------------------- the layout (§3.2, §3.19)

REGION_NAMES = (
    "input_L", "input_R", "output_L", "output_R", "body", "ear", "voice",
    "interior_0", "interior_1", "interior_2", "interior_3", "interior_4", "interior_5",
)
INPUT_CENTRE = (0.0, 0.0, 0.7)          # Stage 1 §4.2; split by the mirror plane (dev value)
OUTPUT_R_CENTRE = (0.35, 0.0, -0.7)     # Stage 1 §4.2; output_L is its mirror image
BODY_CENTRE = (0.0, 0.6, 0.0)           # dev value (§3.19 3(a) option 1)
EAR_CENTRE = (0.0, -0.6, 0.3)           # dev value (§3.19 5(a) option 1)
VOICE_CENTRE = (0.0, -0.6, -0.3)        # dev value (§3.19 5(a) option 1)
N_INTERIOR_HALF = 3                     # 3 drawn on the right, mirrored to the left (§3.2)
INNER_REGIONS = tuple(n for n in REGION_NAMES if n.startswith("interior_"))
OUTPUT_REGIONS = ("output_L", "output_R")
_X = 0


def _mirror(a: np.ndarray) -> np.ndarray:
    m = np.array(a, dtype=np.float64, copy=True)
    m[..., _X] *= -1.0
    return m


def mirror_partner() -> dict[str, str]:
    """Each region's mirror image across x = 0."""
    pairs = {"input_L": "input_R", "output_L": "output_R"}
    for k in range(N_INTERIOR_HALF):
        pairs[f"interior_{k}"] = f"interior_{k + N_INTERIOR_HALF}"
    out = {}
    for a, b in pairs.items():
        out[a], out[b] = b, a
    for n in ("body", "ear", "voice"):
        out[n] = n
    return out


def region_centres(cfg: dict[str, Any]) -> np.ndarray:
    """Centres in REGION_NAMES order. The 3 right-side interior centres come from the fixed
    region seed (folded to x > 0); the left ones are their mirror images."""
    seed = config_mod.require(cfg, "regions.centre_seed")
    max_radius = config_mod.require(cfg, "regions.interior_max_radius")
    right = geometry.sample_ball(np.random.default_rng(seed), N_INTERIOR_HALF, max_radius)
    right[:, _X] = np.abs(right[:, _X])
    out_r = np.array(OUTPUT_R_CENTRE)
    rows = [INPUT_CENTRE, INPUT_CENTRE, _mirror(out_r), out_r, BODY_CENTRE, EAR_CENTRE, VOICE_CENTRE]
    return np.vstack([np.array(rows, dtype=np.float64), right, _mirror(right)])


def mirrored_layout(cfg: dict[str, Any]):
    """The ``layout`` callable for ``geometry.build_geometry``: half the points uniform in
    the right half-ball (from the geometry stream), the other half their mirror images;
    each point joins its nearest centre, and the input region is split by the mirror plane."""
    centres = region_centres(cfg)
    # nearest-centre search over distinct centres: the input centre once
    uniq = np.vstack([centres[:1], centres[2:]])

    def build(rng: np.random.Generator, n0: int, radius: float):
        if n0 % 2:
            raise geometry.GeometryError("a mirrored layout needs an even N0 (STAGE3_SPEC_DRAFT.md §3.2)")
        half = geometry.sample_ball(rng, n0 // 2, radius)
        half[:, _X] = np.abs(half[:, _X])
        points = np.vstack([half, _mirror(half)])
        _, nearest = cKDTree(uniq).query(points, k=1)
        nearest = np.asarray(nearest, dtype=np.int64)
        region_id = np.where(nearest == 0, np.where(points[:, _X] < 0.0, 0, 1), nearest + 1)
        return points, REGION_NAMES, centres, region_id.astype(np.int64)

    return build


def region_index(geom) -> dict[str, np.ndarray]:
    return {n: np.flatnonzero(geom.region_id == i).astype(np.int64) for i, n in enumerate(geom.region_names)}


# ---------------------------------------------------------------- substrate and engine

N0 = 2000                 # dev size, as in 2a
G_START = 1.45            # decided 18 Nov
REFERENCE_FILE = "reference_mirrored_N{n0}.json"
_POKE_SEED_OFFSET = 1_000_003


def stage3_config(base_cfg: dict[str, Any], gain: float = G_START, n0: int = N0) -> dict[str, Any]:
    spec = _spec(0, gain, n0)
    cfg = config_mod.apply_overrides(runner._run_config(base_cfg, spec), stage2a_lock.LOCKED_OVERRIDES)
    return config_mod.apply_overrides(cfg, {"input.region": "input_L"})


def _spec(seed: int, gain: float, n0: int) -> "runner.RunSpec":
    return runner.RunSpec(run_id=f"stage3_dev_s{seed}", leg="stage3_dev", n0=n0, gain=gain, mode="excitable",
                          seed=seed, r_poke=0.0, bins_after_transient=1, tail_bins=0, early_stop=False,
                          dev=True, reportable=False)


def reference_constants(cfg: dict[str, Any], n0: int = N0) -> dict[str, Any]:
    """dt, bin width, n_ref and delta re-derived on the mirrored reference geometry
    (calibration seed, baseline stiffness), as Stage 1 §4.10 does for its layout."""
    seed = config_mod.require(cfg, "calibration.reference_seed")
    ref_cfg = config_mod.apply_overrides(cfg, {"points.n0": n0, "firing.G": 1.0})
    rng = np.random.default_rng(seed)
    geom = geometry.build_geometry(ref_cfg, rng, layout=mirrored_layout(ref_cfg))
    inter = interior.build_interior(geom, ref_cfg, rng)
    table = lines.build_lines(geom, inter, ref_cfg)
    return {"n0": n0, "calibration_seed": int(seed), "layout": "mirrored (Stage 3)", "dt": float(table.dt),
            "bin_steps": int(table.bin_steps), "n_ref": int(table.n_ref), "delta": float(inter.delta),
            "delta_over_r_p": float(inter.stats["delta_over_r_p"]), "timing": table.stats["timing"],
            "region_populations": geom.stats["region_populations"]}


def get_reference(root: Path, cfg: dict[str, Any], n0: int = N0) -> dict[str, Any]:
    path = Path(root) / REFERENCE_FILE.format(n0=n0)
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    ref = reference_constants(cfg, n0)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(ref, indent=2), encoding="utf-8")
    return ref


def build_engine(cfg: dict[str, Any], frozen: dict[str, Any], seed: int):
    """One layout's engine: mirrored points and regions, random (unmirrored) wiring, the
    frozen mirrored clock and delta, locked A6 + B2, the kernel's own pokes off."""
    rng = np.random.default_rng(seed)
    geom = geometry.build_geometry(cfg, rng, layout=mirrored_layout(cfg))
    inter = interior.build_interior(geom, cfg, rng, delta=frozen["delta"])
    mechanisms.draw_calming(geom, cfg, rng)
    table = lines.build_lines(geom, inter, cfg, frozen=frozen)
    engine = sim.build_sim(geom, table, cfg, poke_seed=seed + _POKE_SEED_OFFSET, r_poke=0.0)
    engine.stage3_inter = inter          # kept for the watch window's real thread paths only
    if engine.lam_step != 0.0:
        raise sim.SimError("Stage 3: the kernel's own random pokes must be off (no background pokes, 18 Nov)")
    return engine


def bin_tu(engine) -> float:
    return float(engine.lines.dt * engine.lines.bin_steps)


# ---------------------------------------------------------------- the world (§3.20)

FOOD_DISTANCE = 3                 # decided 18 Nov
SMELL_MAX = 20.0                  # decided 18 Nov: linear, up to 20 per time unit at 1 step
TIME_LIMIT_WINDOWS = 10           # decided 18 Nov
SIDE_BLOCK = 10                   # decided 6 Nov: equal L/R counts per block of 10
GAP_WINDOWS = 10                  # dev value (§3.24 option 1): windows from a meal or vanish to the next food
WINDOW_TAU = 25.0                 # dev value (§3.19 2(a) option 1): one move window = tau_rate time units
CLAMP_CYCLE = (3, 2, 1)           # dev probe only: the food distance of successive episodes
LEFT = -1
STILL = 0
RIGHT = 1
EV_NONE = 0
EV_SPAWN = 1
EV_EAT = 2
EV_VANISH = 3
EV_DEATH = 4

# energy, in units of one food: set-point 3 (decided 19 Nov: start and refill to 3 food units), floor 0
SETPOINT = 3.0
FLOOR = 0.0                       # hunger reaches its cap here
DEATH_LEVEL = 0.0                 # decided 19 Nov: Sage uses all of it; death at zero, never revived
FOOD_VALUE = 1.0
HUNGER_CAP = 20.0                 # dev value (§3.19 3(c) option 1), pokes per time unit
MOVE_COST = 0.02                  # dev value (§3.19 2(c) option 1), 2% of a food
SIGNAL_TAU_WINDOWS = 30.0         # dev value: about 3 meal intervals (§3.19 4(b) option 1)
TANK_CAP = SETPOINT               # decided 19 Nov (second message): the tank holds at most 3 food units

# damage (decided 19 Nov: in the bottom 20% of the reserve points die permanently, chosen at
# random, faster the deeper into that zone; death at zero). §3.34 item 3.
DAMAGE_ZONE = 0.2                 # decided 19 Nov: the bottom 20% of the reserve
DAMAGE_SHAPE = "linear"           # dev value (§3.34 item 3 option 1): hazard proportional to the depth into the zone
DAMAGE_SHARE = 0.10               # dev value (§3.34 item 3): starving at the resting drain loses this share by zero
DAMAGE_EXPONENT = {"linear": 1.0, "quadratic": 2.0, "sqrt": 0.5}
DEAD_REST = 2 ** 62               # a dead point's rest counter: it never fires again (§3.7 item 3 option 1)
_DAMAGE_SEED_OFFSET = 7_000_003   # the damage draws have their own stream, so they never shift the world's


@dataclass
class WorldParams:
    mode: str = "life"            # "life", "clamped" (food at a fixed distance, Sage cannot move), "nofood"
    window_bins: int = 0
    energy_counted: bool = False  # False: energy held at the set-point (no hunger pokes)
    firing_cost: float = 0.0      # per firing, scaled by all points / living points
    gap_windows: int = GAP_WINDOWS
    signal_start: float = 0.0     # decided 19 Nov: the resting drain per window measured during settling
    damage_rate: float = 0.0      # per-point death hazard per window at the very bottom of the zone (0: no damage)
    damage_shape: str = DAMAGE_SHAPE


def smell_rate(d: int) -> float:
    """Decided 18 Nov: linear, SMELL_MAX at 1 step, SMELL_MAX / FOOD_DISTANCE at 3, 0 beyond."""
    if d < 1 or d > FOOD_DISTANCE:
        return 0.0
    return SMELL_MAX * (FOOD_DISTANCE + 1 - d) / FOOD_DISTANCE


def hunger_rate(energy: float, setpoint: float = SETPOINT) -> float:
    """0 at or above the set-point, rising linearly to the cap at the floor; capped below it."""
    frac = (setpoint - energy) / (setpoint - FLOOR)
    return HUNGER_CAP * min(max(frac, 0.0), 1.0)


def damage_depth(energy: float) -> float:
    """How deep the energy is into the damage zone: 0 at the zone's top (and above), 1 at zero."""
    zone = DAMAGE_ZONE * SETPOINT
    return min(max((zone - energy) / zone, 0.0), 1.0)


def damage_rate_for(share: float, drain: float, shape: str = DAMAGE_SHAPE) -> float:
    """The hazard at the bottom of the zone such that a Sage that falls through the whole zone at
    the resting drain (``drain`` food units per window) loses ``share`` of its points on the way
    (§3.34 item 3). The hazard at depth d is rate x d^k; a steady fall spends zone / drain windows
    in the zone, where the mean of d^k is 1 / (k + 1)."""
    if not 0.0 <= share < 1.0 or not drain > 0.0:
        raise ValueError("need 0 <= share < 1 and drain > 0")
    k = DAMAGE_EXPONENT[shape]
    windows = DAMAGE_ZONE * SETPOINT / drain
    return float(-np.log1p(-share) / (windows / (k + 1.0)))


def move_of(left: int, right: int) -> int:
    """Decided 19 Nov: no threshold. The output side that fired more in the window moves Sage
    one step that way; an exact tie is staying still (free). No added randomness."""
    if left > right:
        return LEFT
    if right > left:
        return RIGHT
    return STILL


@dataclass
class WorldState:
    pos: int = 0
    food: int | None = None       # the food's position, or None
    food_age: int = 0             # move windows since it appeared
    gap: int = GAP_WINDOWS        # windows left until the next food
    queue: list = field(default_factory=list)
    episodes: int = 0
    energy: float = SETPOINT
    energy_prev: float = SETPOINT
    signal_avg: float = 0.0
    dead: bool = False
    death_bin: int = -1
    rng: dict = field(default_factory=dict)
    food_wasted: float = 0.0      # food lost to the tank cap
    dead_points: list = field(default_factory=list)   # damage: point ids, in the order they died
    death_windows: list = field(default_factory=list)  # damage: the bin each died in
    damage_rng: dict = field(default_factory=dict)


class World:
    """The track (no ends), the food, the energy tank, and the pokes they make."""

    def __init__(self, engine, params: WorldParams, seed: int, state: WorldState | None = None):
        self.p = params
        reg = region_index(engine.geom)
        self.sets = {"L": reg["input_L"], "R": reg["input_R"], "body": reg["body"]}
        self.n = engine.geom.n_points
        self.rest = engine.rest           # damage pins a dead point's rest counter
        self.dt = float(engine.lines.dt)
        self.bin_steps = int(engine.lines.bin_steps)
        self.rng = np.random.Generator(np.random.PCG64(seed))
        self.damage_rng = np.random.Generator(np.random.PCG64(seed + _DAMAGE_SEED_OFFSET))
        self.s = state if state is not None else WorldState(gap=params.gap_windows, signal_avg=params.signal_start)
        self.sync()

    def sync(self) -> None:
        """Take the random streams and the living count from the state (after a resume)."""
        if self.s.rng:
            self.rng.bit_generator.state = self.s.rng
        if self.s.damage_rng:
            self.damage_rng.bit_generator.state = self.s.damage_rng
        self.alive = self.n - len(self.s.dead_points)

    # -- what the world sends in this bin
    def food_side(self) -> int:
        if self.s.food is None:
            return STILL
        return LEFT if self.s.food < self.s.pos else RIGHT

    def distance(self) -> int:
        return -1 if self.s.food is None else abs(self.s.food - self.s.pos)

    def rates(self) -> dict[str, float]:
        out = {"L": 0.0, "R": 0.0, "body": 0.0}
        side = self.food_side()
        if side != STILL:
            out["L" if side == LEFT else "R"] = smell_rate(self.distance())
        if self.p.energy_counted:
            out["body"] = hunger_rate(self.s.energy)
        return out

    def pokes_for_bin(self) -> tuple[np.ndarray, np.ndarray, dict[str, int]]:
        """(step offsets within the bin, points), sorted by offset, and counts per source."""
        offs, pts, counts = [], [], {}
        for name, rate in self.rates().items():
            c = self.rng.poisson(rate * self.dt, size=self.bin_steps) if rate > 0.0 else np.zeros(self.bin_steps, int)
            total = int(c.sum())
            counts[name] = total
            if total:
                group = self.sets[name]
                offs.append(np.repeat(np.arange(self.bin_steps), c))
                pts.append(group[self.rng.integers(0, group.size, size=total)])
        if not offs:
            return np.zeros(0, np.int64), np.zeros(0, np.int64), counts
        o, q = np.concatenate(offs), np.concatenate(pts)
        order = np.argsort(o, kind="stable")
        return o[order], q[order], counts

    # -- what the world does with Sage's firing
    def spend_firing(self, n_firings: int) -> None:
        if self.p.energy_counted:
            self.s.energy -= self.p.firing_cost * n_firings * (self.n / self.alive)

    def apply_damage(self, bins_done: int) -> int:
        """Damage, once per bin: each living point dies with probability 1 - exp(-h / window_bins),
        h = damage_rate x depth^k. The dead are drawn at random (own stream) and never fire again;
        their junctions keep scattering (§3.7 item 3 option 1). Returns how many died."""
        if not self.p.energy_counted or self.p.damage_rate <= 0.0 or self.s.dead:
            return 0
        d = damage_depth(self.s.energy)
        if d <= 0.0:
            return 0
        h = self.p.damage_rate * d ** DAMAGE_EXPONENT[self.p.damage_shape]
        prob = -np.expm1(-h / self.p.window_bins)
        living = np.setdiff1d(np.arange(self.n), np.asarray(self.s.dead_points, np.int64), assume_unique=True)
        k = int(self.damage_rng.binomial(living.size, prob))
        if k:
            pick = np.sort(self.damage_rng.choice(living, size=k, replace=False))
            self.rest[pick] = DEAD_REST
            self.s.dead_points.extend(int(x) for x in pick)
            self.s.death_windows.extend([int(bins_done)] * k)
            self.alive -= k
        return k

    def check_death(self, bins_done: int) -> bool:
        """Death at zero (decided 19 Nov), checked after every bin and after every move."""
        if self.p.energy_counted and not self.s.dead and self.s.energy <= DEATH_LEVEL:
            self.s.dead, self.s.death_bin = True, int(bins_done)
        return self.s.dead

    def end_window(self, left: int, right: int) -> dict[str, Any]:
        s = self.s
        move = move_of(left, right)
        event = EV_NONE
        if self.p.mode != "clamped" and move != STILL:
            s.pos += move
            if self.p.energy_counted:
                s.energy -= MOVE_COST
        if s.food is not None:
            if s.food == s.pos:
                event = EV_EAT
                if self.p.energy_counted:
                    s.energy += FOOD_VALUE          # decided 18 Nov: all at once
                    if s.energy > TANK_CAP:         # decided 19 Nov: the tank holds at most 3
                        s.food_wasted += s.energy - TANK_CAP
                        s.energy = TANK_CAP
                s.food, s.gap = None, self.p.gap_windows
            else:
                s.food_age += 1
                if s.food_age >= TIME_LIMIT_WINDOWS:
                    event = EV_VANISH
                    s.food, s.gap = None, self.p.gap_windows
        elif self.p.mode != "nofood":
            s.gap -= 1
            if s.gap <= 0:
                if not s.queue:
                    block = [LEFT] * (SIDE_BLOCK // 2) + [RIGHT] * (SIDE_BLOCK // 2)
                    s.queue = [int(x) for x in self.rng.permutation(block)]
                side = s.queue.pop(0)
                d = CLAMP_CYCLE[s.episodes % len(CLAMP_CYCLE)] if self.p.mode == "clamped" else FOOD_DISTANCE
                s.food, s.food_age, event = s.pos + side * d, 0, EV_SPAWN
                s.episodes += 1
        change = s.energy - s.energy_prev
        signal = change - s.signal_avg                 # never-silent form (decided 18 Nov)
        s.signal_avg += (change - s.signal_avg) / SIGNAL_TAU_WINDOWS
        s.energy_prev = s.energy
        return {"move": move, "event": event, "signal": signal}

    def state(self) -> WorldState:
        self.s.rng = self.rng.bit_generator.state
        self.s.damage_rng = self.damage_rng.bit_generator.state
        return self.s


# ---------------------------------------------------------------- learning: path valence (§3.30)

TRACE_WINDOWS = 5.0               # dev value (§3.25 item 1 option 1): the trace fades with this time constant
OWN_AVG_WINDOWS = SIGNAL_TAU_WINDOWS   # dev value (§3.30 item 2 option 1): a thread's own recent average
LEARN_RATE = 0.1                  # dev value (§3.30 item 3 option 1): a full trace and a signal of 1 change strength by 0.1
STRENGTH_MIN = 0.5                # dev value (§3.30 item 4 option 1): hard bounds, held inside like A6's floor/ceiling
STRENGTH_MAX = 2.0
LEARN_FIELDS = ("strength_mean", "strength_sd", "at_min", "at_max", "change_abs", "trace_mean", "credit_pos",
                "credit_neg", "trace_abs")
CREDIT_MODE = "action"            # §3.34 item 1: the trace grows with what the thread fed the winning side
REACH_PER_HOP = 0.5               # dev value (§3.34 item 1 option 1): a contact passes on 0.5 per line (CLAUDE.md §4.7)


@dataclass
class LearnParams:
    enabled: bool = False         # False: strengths never change (the learning-off twin); traces still recorded
    trace_windows: float = TRACE_WINDOWS
    avg_windows: float = OWN_AVG_WINDOWS
    rate: float = LEARN_RATE
    strength_min: float = STRENGTH_MIN
    strength_max: float = STRENGTH_MAX
    credit: str = CREDIT_MODE     # "action" (19 Nov, second message) or "activity" (the first build, §3.30)
    reach_per_hop: float = REACH_PER_HOP


def output_reach(geom, per_hop: float = REACH_PER_HOP) -> dict[int, np.ndarray]:
    """Per point, how near it is to each output: per_hop ** (threads to the nearest point of that
    output; 0 inside it); 0 if it cannot reach it. From the layout only."""
    from scipy.sparse import csgraph, csr_matrix

    th = np.asarray(geom.threads, np.int64)
    n = geom.n_points
    adj = csr_matrix((np.ones(2 * th.shape[0]), (np.r_[th[:, 0], th[:, 1]], np.r_[th[:, 1], th[:, 0]])), shape=(n, n))
    reg = region_index(geom)
    out = {}
    for side, name in ((LEFT, "output_L"), (RIGHT, "output_R")):
        hops = csgraph.shortest_path(adj, unweighted=True, indices=reg[name], directed=False).min(0)
        out[side] = np.where(np.isfinite(hops), per_hop ** np.where(np.isfinite(hops), hops, 0.0), 0.0)
    return out


class Learner:
    """Path valence. Per thread, per move window:

    * activity x = strikes sent down the thread in the window (a firing of either host sends
      one strike down each of the host's connected threads, the strikes B2 already counts);
    * excess = max(0, x - m), m the thread's own recent average (an exponential average over
      ``avg_windows``, started at its activity in the last stretch of settling); then m is
      updated with x;
    * credit "action" (§3.34 item 1 option 1): push = (what its strikes fed the winning output)
      - (what they fed the losing output), in [-1, 1]. A strike from host a travels toward host
      b, so it feeds output X by reach_X(b) (``output_reach``); push averages this over the
      window's strikes from both hosts. A tie (no move) has no winner: push 0. No threshold;
    * trace e <- e * exp(-1 / trace_windows) + push * excess / x_ref, x_ref the mean starting
      average over threads (one fixed scale, so ``rate`` is a plain number); credit "activity"
      (the first build) leaves push out;
    * credit = signal * e; with learning on, strength <- clip(strength + rate * credit,
      strength_min, strength_max), used from the next bin on.

    It reads only the firing counts and the signal, and uses no random draw.
    """

    def __init__(self, engine, params: LearnParams, start_avg: np.ndarray):
        from scipy import sparse

        if not engine.tire_on or engine.thread_gain.shape[0] != engine.geom.n_threads:
            raise sim.SimError("Stage 3 learning needs B2 on (the strikes it scales)")
        self.p = params
        self.engine = engine
        if params.credit not in ("action", "activity"):
            raise ValueError(f"unknown credit mode {params.credit!r}")
        indptr = engine.lines.point_inject_indptr
        owner = np.repeat(np.arange(engine.geom.n_points), np.diff(indptr))
        th = engine.inject_thread
        shape = (engine.geom.n_threads, engine.geom.n_points)
        self.M = sparse.csr_matrix((np.ones(th.size), (th, owner)), shape=shape)
        hosts = np.asarray(engine.geom.threads, np.int64)
        from_a = owner == hosts[th, 0]
        self.Ma = sparse.csr_matrix((np.ones(int(from_a.sum())), (th[from_a], owner[from_a])), shape=shape)
        self.Mb = sparse.csr_matrix((np.ones(int((~from_a).sum())), (th[~from_a], owner[~from_a])), shape=shape)
        reach = output_reach(engine.geom, params.reach_per_hop)
        # a strike from a feeds X by reach_X(b); from b, by reach_X(a)
        self.feed = {s: (reach[s][hosts[:, 1]], reach[s][hosts[:, 0]]) for s in (LEFT, RIGHT)}
        start_avg = np.asarray(start_avg, np.float64)
        if start_avg.shape != (engine.geom.n_threads,):
            raise ValueError("start_avg needs one value per thread")
        self.x_ref = float(start_avg.mean())
        if not self.x_ref > 0.0:
            raise ValueError("the threads were silent in settling; no learning scale")
        self.keep = float(np.exp(-1.0 / params.trace_windows))
        n = engine.geom.n_threads
        self.avg = start_avg.copy()
        self.trace = np.zeros(n)
        # reported only: credit (signal x trace) summed over meal windows by food side, and over all
        self.credit = {"meal_L": np.zeros(n), "meal_R": np.zeros(n), "all": np.zeros(n)}

    def activity(self, point_counts: np.ndarray) -> np.ndarray:
        return self.M @ np.asarray(point_counts, np.float64)

    def push(self, point_counts: np.ndarray, move: int) -> np.ndarray:
        """Per thread, what its strikes this window fed the winning output minus the losing one."""
        if move == STILL:
            return np.zeros(self.M.shape[0])
        c = np.asarray(point_counts, np.float64)
        sa, sb = self.Ma @ c, self.Mb @ c
        (wa, wb), (la, lb) = self.feed[move], self.feed[-move]
        tot = sa + sb
        num = sa * (wa - la) + sb * (wb - lb)
        return np.divide(num, tot, out=np.zeros_like(num), where=tot > 0)

    def end_window(self, point_counts: np.ndarray, signal: float, meal_side: int = STILL,
                   move: int = STILL) -> tuple:
        x = self.activity(point_counts)
        excess = np.maximum(x - self.avg, 0.0)
        self.avg += (x - self.avg) / self.p.avg_windows
        gain = excess / self.x_ref
        if self.p.credit == "action":
            gain = gain * self.push(point_counts, move)
        self.trace = self.trace * self.keep + gain
        credit = signal * self.trace
        self.credit["all"] += credit
        if meal_side == LEFT:
            self.credit["meal_L"] += credit
        elif meal_side == RIGHT:
            self.credit["meal_R"] += credit
        g = self.engine.thread_gain
        change = 0.0
        if self.p.enabled:
            new = np.clip(g + self.p.rate * credit, self.p.strength_min, self.p.strength_max)
            change = float(np.abs(new - g).sum())
            g[:] = new
        return (float(g.mean()), float(g.std()), int((g <= self.p.strength_min).sum()),
                int((g >= self.p.strength_max).sum()), change, float(self.trace.mean()),
                float(credit[credit > 0].sum()), float(credit[credit < 0].sum()), float(np.abs(self.trace).mean()))

    def state(self) -> dict[str, np.ndarray]:
        return {"avg": self.avg, "trace": self.trace, "strength": self.engine.thread_gain,
                **{f"credit_{k}": v for k, v in self.credit.items()}}

    def load(self, z) -> None:
        self.avg[:] = z["avg"]
        self.trace[:] = z["trace"]
        self.engine.thread_gain[:] = z["strength"]
        for k in self.credit:
            self.credit[k][:] = z[f"credit_{k}"]


# ---------------------------------------------------------------- the drive loop

WINDOW_FIELDS = ("left", "right", "move", "pos", "food_side", "distance", "event", "energy", "hunger",
                 "signal", "smell_pokes", "hunger_pokes", "alive")
THETA_RECORD_EVERY = 1000         # bins
CHECK_EVERY_WINDOWS = 48          # a checkpoint about every 10,000 bins


def window_bins(engine) -> int:
    return int(round(WINDOW_TAU / bin_tu(engine)))


def _events(n: int, bin_steps: int):
    cap = n * (bin_steps + 1)
    return np.zeros(cap, np.int64), np.zeros(cap, np.int64), np.zeros(cap, np.int8)


def advance_bin(engine, world: World, ev, region_of: np.ndarray, n_regions: int, fired: list | None = None,
                point_counts: np.ndarray | None = None):
    """One bin with the world's pokes. Returns (per-region firings, poked firings, poke counts).
    If ``fired`` is a list, the ids of the points that fired are appended to it (watch-only).
    If ``point_counts`` is given, each point's firings are added to it (for learning)."""
    offs, pts, counts = world.pokes_for_bin()
    start = engine.step
    reg = np.zeros(n_regions, np.int64)
    poked = 0
    i = 0
    done = 0
    bs = engine.lines.bin_steps
    while done < bs:
        # raise every poke due at this step, then run to the next step with a poke (or the bin end)
        while i < offs.size and offs[i] == done:
            engine.poked[pts[i]] = 1
            i += 1
        nxt = int(offs[i]) if i < offs.size else bs
        k, _ = engine.advance(nxt - done, ev)
        if k:
            reg += np.bincount(region_of[ev[0][:k]], minlength=n_regions)
            poked += int(ev[2][:k].sum())
            if fired is not None:
                fired.append(ev[0][:k].copy())
            if point_counts is not None:
                point_counts += np.bincount(ev[0][:k], minlength=point_counts.size)
        done = nxt
    assert engine.step == start + bs
    world.spend_firing(int(reg.sum()))
    return reg, poked, counts


# ---------------------------------------------------------------- watch-only frames (§3.23)

FRAME_BINS = 10                   # §3.19 8(b) option 1: a frame every 10 bins
FRAMES_FILE = "frames.jsonl"
LAYOUT_FILE = "layout.json"
FRAME_FORMAT = "sage-stage3-frames-1"
POSITION_DECIMALS = 4             # layout coordinates in the watch file
VALUE_DECIMALS = 6                # energy and signal in a frame
RATE_DECIMALS = 4                 # poke rates in a frame


def _ids_b64(ids: np.ndarray) -> str:
    return base64.b64encode(np.unique(ids).astype("<u2").tobytes()).decode("ascii")


def layout_payload(engine) -> dict[str, Any]:
    """The exact structure the run uses: every point, its region, and every thread's real path
    (free end at host A's exit, chord A, across to host B's entry, chord B, free end), no
    subsampling. Read by the watch window only."""
    geom, inter = engine.geom, engine.stage3_inter
    ends = inter.chord_of_thread_end
    o, d, h = inter.chord_origin, inter.chord_dir, inter.chord_half[:, None]
    exit_, entry = o - h * d, o + h * d
    a, b = ends[:, 0], ends[:, 1]
    paths = np.stack([exit_[a], entry[a], entry[b], exit_[b]], axis=1)       # (E, 4, 3)
    return {"format": "sage-stage3-layout-1", "region_names": list(geom.region_names),
            "points": np.round(geom.points, POSITION_DECIMALS).tolist(), "point_region": geom.region_id.astype(int).tolist(),
            "thread_paths": np.round(paths, POSITION_DECIMALS).tolist(), "thread_long": geom.thread_long.astype(bool).tolist(),
            "n_points": int(geom.n_points), "n_threads": int(geom.n_threads)}


class FrameWriter:
    """Appends one JSON line per frame. Never read by the simulation. On resume it keeps the
    frames up to the checkpoint and drops any written after it, so the file matches the life."""

    def __init__(self, path: Path, header: dict[str, Any]):
        self.path = Path(path)
        self.header = dict(header, type="header", format=FRAME_FORMAT, frame_bins=FRAME_BINS)
        self.h = None

    def open(self, start_bin: int) -> None:
        keep = [json.dumps(self.header)]
        if start_bin > 0 and self.path.is_file():
            for line in self.path.read_text(encoding="utf-8").splitlines()[1:]:
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    break
                if rec.get("b", 0) <= start_bin:
                    keep.append(line)
        tmp = self.path.with_name(self.path.name + ".partial")
        tmp.write_text("\n".join(keep) + "\n", encoding="utf-8")
        tmp.replace(self.path)
        self.h = self.path.open("a", encoding="utf-8")

    def write(self, rec: dict[str, Any]) -> None:
        self.h.write(json.dumps(rec, separators=(",", ":")) + "\n")
        self.h.flush()

    def close(self) -> None:
        if self.h is not None:
            self.h.close()
            self.h = None


def _frame(world: World, b: int, w: int, fired: list, lr) -> dict[str, Any]:
    r = world.rates()
    ids = np.concatenate(fired) if fired else np.zeros(0, np.int64)
    return {"b": int(b), "w": int(w), "f": _ids_b64(ids), "n": int(ids.size), "E": round(float(world.s.energy), VALUE_DECIMALS),
            "H": round(r["body"], RATE_DECIMALS), "sL": round(r["L"], RATE_DECIMALS), "sR": round(r["R"], RATE_DECIMALS), "pos": int(world.s.pos),
            "food": world.s.food, "age": int(world.s.food_age), "lw": int(lr[0]), "rw": int(lr[1]),
            "alive": int(world.alive)}


# ---------------------------------------------------------------- the drive loop


def drive(engine, world: World, n_windows: int, folder: Path, *, label: str, interrupt_at: int | None = None,
          on_checkpoint=None, frames: FrameWriter | None = None, learner: Learner | None = None):
    """Run up to ``n_windows`` move windows (the life cap), resuming from ``folder``'s
    checkpoint if any. A life ends early when Sage dies (energy at zero, energy counted).

    Saves per bin: firings per region and poked firings; per window: WINDOW_FIELDS; the mean
    threshold every THETA_RECORD_EVERY bins; with a learner, LEARN_FIELDS per window. Checkpoints every CHECK_EVERY_WINDOWS windows
    (series first, then the world, then the engine snapshot). Returns the series dict, cut at
    death (``lived_bins``; ``death_bin`` is -1 for a life that reached the cap).
    """
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    W = world.p.window_bins
    n_bins = n_windows * W
    names = engine.geom.region_names
    nreg = len(names)
    region_of = engine.geom.region_id.astype(np.int64)
    out_l, out_r = names.index("output_L"), names.index("output_R")
    series = {"region_counts": np.zeros((n_bins, nreg), np.int32), "poked": np.zeros(n_bins, np.int32),
              "window": np.zeros((n_windows, len(WINDOW_FIELDS)), np.float64), "theta": [],
              "learn": np.zeros((n_windows, len(LEARN_FIELDS)), np.float64)}
    lrn = folder / "progress_learning.npz"
    w0 = 0
    prog, ser, wst = folder / "progress.npz", folder / "progress_series.npz", folder / "progress_world.json"
    if prog.is_file() and ser.is_file() and wst.is_file():
        meta = snapshot.load_snapshot(prog, engine)
        w0 = int(meta["meta"]["window"])
        with np.load(ser) as z:
            if int(z["w"]) != w0:
                raise RuntimeError(f"{ser} does not match {prog}")
            series["region_counts"][: w0 * W] = z["region_counts"][: w0 * W]
            series["poked"][: w0 * W] = z["poked"][: w0 * W]
            series["window"][:w0] = z["window"][:w0]
            series["theta"] = [tuple(r) for r in z["theta"]]
            series["learn"][:w0] = z["learn"][:w0]
        if learner is not None:
            with np.load(lrn) as z:
                if int(z["w"]) != w0:
                    raise RuntimeError(f"{lrn} does not match {prog}")
                learner.load(z)
        st = json.loads(wst.read_text(encoding="utf-8"))
        world.s = WorldState(**st)
        world.sync()
    if frames is not None:
        frames.open(w0 * W)
    ev = _events(engine.geom.n_points, engine.lines.bin_steps)
    lived_windows = n_windows
    fired = [] if frames is not None else None      # carried across windows: a frame is every FRAME_BINS bins
    counts = np.zeros(engine.geom.n_points, np.int64) if learner is not None else None
    try:
        for w in range(w0, n_windows):
            lr = np.zeros(2, np.int64)
            if counts is not None:
                counts[:] = 0
            smell = hunger = 0
            side, dist = world.food_side(), world.distance()
            died = False
            for j in range(W):
                b = w * W + j
                reg, pk, pokes = advance_bin(engine, world, ev, region_of, nreg, fired, counts)
                series["region_counts"][b] = reg
                series["poked"][b] = pk
                lr += (reg[out_l], reg[out_r])
                smell += pokes["L"] + pokes["R"]
                hunger += pokes["body"]
                if (b + 1) % THETA_RECORD_EVERY == 0:
                    series["theta"].append((float(b + 1), float(engine.theta_now.mean())))
                world.apply_damage(b + 1)
                died = world.check_death(b + 1)
                if frames is not None and ((b + 1) % FRAME_BINS == 0 or died):
                    rec = _frame(world, b + 1, w, fired, lr)
                    if died:
                        rec["ev"] = EV_DEATH
                    frames.write(rec)
                    fired.clear()
                if died:
                    break
            if died:
                series["window"][w] = (lr[0], lr[1], STILL, world.s.pos, side, dist, EV_DEATH, world.s.energy,
                                       world.rates()["body"], 0.0, smell, hunger, world.alive)
                lived_windows = w + 1
                break
            hunger_now = world.rates()["body"]
            res = world.end_window(int(lr[0]), int(lr[1]))
            event = res["event"]
            if world.check_death((w + 1) * W):
                event = EV_DEATH
            series["window"][w] = (lr[0], lr[1], res["move"], world.s.pos, side, dist, event, world.s.energy,
                                   hunger_now, res["signal"], smell, hunger, world.alive)
            if learner is not None and not world.s.dead:
                series["learn"][w] = learner.end_window(counts, float(res["signal"]),
                                                        side if res["event"] == EV_EAT else STILL, int(res["move"]))
            if frames is not None:
                rec = _frame(world, (w + 1) * W, w, [], lr)
                rec.update({"end": 1, "mv": int(res["move"]), "L": int(lr[0]), "R": int(lr[1]), "ev": int(event),
                            "sig": round(float(res["signal"]), VALUE_DECIMALS)})
                frames.write(rec)
            if world.s.dead:
                lived_windows = w + 1
                break
            if (w + 1) % CHECK_EVERY_WINDOWS == 0 and w + 1 < n_windows:
                if frames is not None and fired:            # so a resumed file equals an unbroken one
                    frames.write(_frame(world, (w + 1) * W, w, fired, lr))
                    fired.clear()
                _checkpoint(folder, engine, world, series, w + 1, label, learner)
                if on_checkpoint is not None:
                    on_checkpoint(w + 1)
                if interrupt_at is not None and w + 1 >= interrupt_at:
                    raise KeyboardInterrupt(f"test interrupt at window {w + 1}")
        if frames is not None and not world.s.dead and fired:
            frames.write(_frame(world, n_windows * W, n_windows - 1, fired, np.zeros(2, np.int64)))   # the last bins
    finally:
        if frames is not None:
            frames.close()
    lived_bins = world.s.death_bin if world.s.dead else n_windows * W
    series["region_counts"] = series["region_counts"][:lived_bins]
    series["poked"] = series["poked"][:lived_bins]
    series["window"] = series["window"][:lived_windows]
    series["learn"] = series["learn"][:lived_windows]
    series["theta"] = np.array(series["theta"], np.float64).reshape(-1, 2)
    series["lived_bins"] = int(lived_bins)
    series["death_bin"] = int(world.s.death_bin)
    return series


def _atomic_npz(path: Path, **arrays) -> None:
    tmp = path.with_name(path.name + ".partial")
    with tmp.open("wb") as h:
        np.savez(h, **arrays)
    tmp.replace(path)


def _checkpoint(folder: Path, engine, world: World, series, w: int, label: str, learner=None) -> None:
    _atomic_npz(folder / "progress_series.npz", region_counts=series["region_counts"], poked=series["poked"],
                window=series["window"], theta=np.array(series["theta"], np.float64).reshape(-1, 2),
                learn=series["learn"], w=np.int64(w))
    if learner is not None:
        _atomic_npz(folder / "progress_learning.npz", w=np.int64(w), **learner.state())
    tmp = folder / "progress_world.json.partial"
    tmp.write_text(json.dumps(asdict(world.state())), encoding="utf-8")
    tmp.replace(folder / "progress_world.json")
    snapshot.save_snapshot(folder / "progress.npz", engine, {"window": w, "label": label})


def clear_progress(folder: Path) -> None:
    for name in ("progress.npz", "progress_series.npz", "progress_world.json", "progress_learning.npz"):
        p = Path(folder) / name
        if p.is_file():
            p.unlink()


def save_series(path: Path, series: dict, **extra) -> None:
    _atomic_npz(Path(path), region_counts=series["region_counts"], poked=series["poked"], window=series["window"],
                theta=series["theta"], window_fields=np.array(WINDOW_FIELDS),
                learn=series.get("learn", np.zeros((0, len(LEARN_FIELDS)))), learn_fields=np.array(LEARN_FIELDS),
                lived_bins=np.int64(series.get("lived_bins", series["region_counts"].shape[0])),
                death_bin=np.int64(series.get("death_bin", -1)), **extra)
