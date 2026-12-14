"""The progress dashboard (CLAUDE.md §13.1).

**Presentation only. This module never touches the simulation.** It is written by
the supervisor process, never by a worker, it only ever *reads* status files and
recorded series, and nothing it produces is read back by anything that steps the
substrate.

The queue regenerates ``dashboard.html`` every few minutes. The page carries its
data inside it and refreshes itself, so it works by double-click with no server
and no internet.

Style, matching the viewer: dark background, warm amber glow, firing flaring
brighter.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

__all__ = ["DASHBOARD_NAME", "write_dashboard", "render"]

DASHBOARD_NAME = "dashboard.html"
_CHART_BINS = 240  # the live activity chart shows this many buckets
_NETWORK_POINTS = 900  # points drawn in the static network picture
_NETWORK_THREADS = 1200
_CHART_W, _CHART_H = 760, 150
_NET_W, _NET_H = 340, 340
_SECONDS_PER_HOUR = 3600.0


def _downsample(values: np.ndarray, buckets: int) -> np.ndarray:
    if values.size == 0:
        return np.zeros(0)
    if values.size <= buckets:
        return values.astype(np.float64)
    edges = np.linspace(0, values.size, buckets + 1).astype(int)
    return np.array([values[a:b].max() if b > a else 0.0 for a, b in zip(edges[:-1], edges[1:])])


def _activity_chart(values: np.ndarray) -> str:
    """A small SVG bar chart of firing activity for the current run."""
    series = _downsample(np.asarray(values, dtype=np.float64), _CHART_BINS)
    if series.size == 0:
        return '<p class="muted">no activity recorded yet</p>'
    peak = float(series.max()) or 1.0
    width = _CHART_W / max(1, series.size)
    bars = []
    for index, value in enumerate(series):
        height = max(1.0, (value / peak) * (_CHART_H - 6))
        x = index * width
        y = _CHART_H - height
        bars.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{max(0.7, width - 0.4):.2f}" '
            f'height="{height:.2f}" />'
        )
    return (
        f'<svg viewBox="0 0 {_CHART_W} {_CHART_H}" class="chart" '
        f'preserveAspectRatio="none" role="img" aria-label="firing activity">'
        f'<g class="bars">{"".join(bars)}</g></svg>'
        f'<p class="muted">peak {peak:.0f} events in a bucket &middot; '
        f'{len(values):,} bins so far</p>'
    )


def _network_picture(points: np.ndarray, threads: np.ndarray) -> str:
    """A static rendered picture of the run's network: points and threads."""
    if points.size == 0:
        return '<p class="muted">no geometry available</p>'

    # Orthographic projection down -z, with depth used only for brightness.
    xy = points[:, :2]
    depth = points[:, 2]
    scale = _NET_W / 2.2
    cx, cy = _NET_W / 2, _NET_H / 2
    screen = np.stack([cx + xy[:, 0] * scale, cy - xy[:, 1] * scale], axis=1)
    brightness = (depth - depth.min()) / (np.ptp(depth) or 1.0)

    edges = []
    for a, b in threads:
        x1, y1 = screen[a]
        x2, y2 = screen[b]
        edges.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" />')

    dots = []
    for index in range(points.shape[0]):
        x, y = screen[index]
        opacity = 0.25 + 0.75 * float(brightness[index])
        dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.5" opacity="{opacity:.2f}" />')

    return (
        f'<svg viewBox="0 0 {_NET_W} {_NET_H}" class="network" role="img" '
        f'aria-label="network"><g class="threads">{"".join(edges)}</g>'
        f'<g class="points">{"".join(dots)}</g></svg>'
    )


def _current_run_data(folder: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Activity series, points and threads for the run being shown."""
    activity = np.zeros(0)
    series_path = folder / "series.npz"
    if series_path.is_file():
        try:
            with np.load(series_path) as archive:
                if "activity" in archive:
                    activity = archive["activity"]
                    if activity.ndim > 1:  # a scaled run records one column per G
                        activity = activity.max(axis=1)
        except (OSError, ValueError):
            activity = np.zeros(0)

    points = np.zeros((0, 3))
    threads = np.zeros((0, 2), dtype=int)
    geometry_path = folder / "geometry_preview.npz"
    if geometry_path.is_file():
        try:
            with np.load(geometry_path) as archive:
                points = archive["points"]
                threads = archive["threads"]
        except (OSError, KeyError, ValueError):
            pass
    return activity, points, threads


def save_geometry_preview(folder: Path, geom, rng_seed: int = 0) -> None:
    """Write a small subsample of the geometry for the dashboard picture.

    Called once when a run starts. Presentation only.
    """
    rng = np.random.default_rng(rng_seed)
    n_points = geom.n_points
    take = min(_NETWORK_POINTS, n_points)
    chosen = np.sort(rng.choice(n_points, size=take, replace=False))
    remap = -np.ones(n_points, dtype=np.int64)
    remap[chosen] = np.arange(take)

    keep = (remap[geom.threads[:, 0]] >= 0) & (remap[geom.threads[:, 1]] >= 0)
    threads = remap[geom.threads[keep]]
    if threads.shape[0] > _NETWORK_THREADS:
        threads = threads[rng.choice(threads.shape[0], size=_NETWORK_THREADS, replace=False)]

    np.savez(
        folder / "geometry_preview.npz",
        points=geom.points[chosen],
        threads=threads.astype(np.int64),
    )


def render(progress: dict[str, Any], refresh_seconds: float, run_rows: list[dict[str, Any]],
           chart_svg: str, network_svg: str, generated: str) -> str:
    """The whole page, data included, no server and no network needed."""
    current = progress.get("current")
    current_name = current["run_id"] if current else "none"
    current_pct = f"{current['fraction']:.0%}" if current else "-"
    remaining = progress.get("hours_remaining")
    remaining_text = "not known yet" if remaining is None else f"{remaining:.1f} h"
    done_pct = (
        progress["runs_done"] / progress["runs_total"] if progress["runs_total"] else 0.0
    )

    rows = "".join(
        f'<tr class="{row["state"]}"><td>{row["run_id"]}</td>'
        f'<td>{row["state"]}</td>'
        f'<td class="num">{row["bins_done"]:,}</td>'
        f'<td class="num">{row["total_bins"]:,}</td>'
        f'<td class="num">{row["pct"]}</td></tr>'
        for row in run_rows
    )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="refresh" content="{refresh_seconds:.0f}">
<title>Sage run queue</title>
<style>
  :root {{
    --bg: #0b0906; --panel: #141009; --line: #2a2013;
    --amber: #ffb648; --amber-dim: #8a5a1e; --hot: #fff0d0; --text: #e8ddcb;
    --muted: #8d8071;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 24px 16px 48px; background: var(--bg); color: var(--text);
    font: 15px/1.5 ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
  }}
  .wrap {{ max-width: 1040px; margin: 0 auto; }}
  h1 {{ font-size: 20px; font-weight: 600; margin: 0 0 4px; letter-spacing: .02em; }}
  h2 {{ font-size: 13px; font-weight: 600; text-transform: uppercase;
        letter-spacing: .08em; color: var(--muted); margin: 0 0 10px; }}
  .muted {{ color: var(--muted); font-size: 13px; margin: 6px 0 0; }}
  .panel {{ background: var(--panel); border: 1px solid var(--line); border-radius: 10px;
            padding: 16px 18px; margin-bottom: 16px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
           gap: 12px; }}
  .stat {{ background: #100c07; border: 1px solid var(--line); border-radius: 8px;
           padding: 12px 14px; }}
  .stat .label {{ font-size: 11px; text-transform: uppercase; letter-spacing: .07em;
                  color: var(--muted); }}
  .stat .value {{ font-size: 24px; font-weight: 600; color: var(--amber);
                  text-shadow: 0 0 18px rgba(255,182,72,.35); margin-top: 2px; }}
  .bar {{ height: 8px; border-radius: 4px; background: #241a0e; overflow: hidden;
          margin-top: 12px; }}
  .bar > span {{ display: block; height: 100%;
                 background: linear-gradient(90deg, var(--amber-dim), var(--amber));
                 box-shadow: 0 0 14px rgba(255,182,72,.5); }}
  .cols {{ display: grid; grid-template-columns: 1fr 360px; gap: 16px; }}
  @media (max-width: 860px) {{ .cols {{ grid-template-columns: 1fr; }} }}
  svg.chart {{ width: 100%; height: 150px; display: block; }}
  svg.chart .bars rect {{ fill: var(--amber); filter: drop-shadow(0 0 4px rgba(255,182,72,.6)); }}
  svg.network {{ width: 100%; height: auto; display: block; background: #090705;
                 border-radius: 8px; }}
  svg.network .threads line {{ stroke: var(--amber-dim); stroke-width: .4; opacity: .35; }}
  svg.network .points circle {{ fill: var(--amber); }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
  th, td {{ text-align: left; padding: 5px 8px; border-bottom: 1px solid var(--line); }}
  th {{ color: var(--muted); font-weight: 600; font-size: 11px;
        text-transform: uppercase; letter-spacing: .06em; }}
  td.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  tr.done td {{ color: var(--muted); }}
  tr.running td {{ color: var(--hot); }}
  .scroll {{ max-height: 320px; overflow: auto; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Sage run queue</h1>
  <p class="muted">Generated {generated}. This page reloads itself every
     {refresh_seconds:.0f} seconds. Presentation only &mdash; it never affects a run.</p>

  <div class="panel">
    <div class="grid">
      <div class="stat"><div class="label">Runs done</div>
        <div class="value">{progress['runs_done']} / {progress['runs_total']}</div></div>
      <div class="stat"><div class="label">Runs left</div>
        <div class="value">{progress['runs_left']}</div></div>
      <div class="stat"><div class="label">Time spent</div>
        <div class="value">{progress['elapsed_hours']:.1f} h</div></div>
      <div class="stat"><div class="label">Time remaining</div>
        <div class="value">{remaining_text}</div></div>
      <div class="stat"><div class="label">Stopped early</div>
        <div class="value">{progress['runs_stopped_early']}</div></div>
    </div>
    <div class="bar"><span style="width: {done_pct * 100:.1f}%"></span></div>
  </div>

  <div class="cols">
    <div class="panel">
      <h2>Current run &mdash; {current_name} ({current_pct})</h2>
      {chart_svg}
    </div>
    <div class="panel">
      <h2>Network</h2>
      {network_svg}
      <p class="muted">Subsampled for drawing.</p>
    </div>
  </div>

  <div class="panel">
    <h2>All runs</h2>
    <div class="scroll">
      <table>
        <thead><tr><th>run</th><th>state</th><th>bins done</th><th>bins total</th>
          <th>progress</th></tr></thead>
        <tbody>{rows}</tbody>
      </table>
    </div>
  </div>
</div>
</body>
</html>
"""


def write_dashboard(root: Path, cfg: dict[str, Any], specs) -> Path:
    """Regenerate ``dashboard.html``. Safe to call at any time; never blocks a run."""
    from . import config as config_mod
    from . import provenance
    from . import runner as runner_mod

    refresh = config_mod.require(cfg, "dashboard.refresh_seconds")
    progress = runner_mod.queue_progress(specs)

    rows = []
    for spec in specs:
        status = runner_mod.read_status(Path(spec.folder))
        total = int(status.get("total_bins", spec.total_bins))
        done = int(status.get("bins_done", 0))
        rows.append({
            "run_id": spec.run_id,
            "state": status.get("state", "pending"),
            "bins_done": done,
            "total_bins": total,
            "pct": f"{(done / total * 100) if total else 0:.0f}%",
        })

    current = progress.get("current")
    folder = Path(current["folder"]) if current else None
    if folder is None:
        finished = [s for s in specs if runner_mod.read_status(Path(s.folder)).get("bins_done")]
        folder = Path(finished[-1].folder) if finished else None

    if folder is not None and folder.is_dir():
        activity, points, threads = _current_run_data(folder)
    else:
        activity, points, threads = np.zeros(0), np.zeros((0, 3)), np.zeros((0, 2), dtype=int)

    page = render(
        progress, refresh, rows,
        _activity_chart(activity), _network_picture(points, threads),
        provenance.utc_timestamp(),
    )
    root.mkdir(parents=True, exist_ok=True)
    temporary = root / (DASHBOARD_NAME + ".partial")
    temporary.write_text(page, encoding="utf-8")
    temporary.replace(root / DASHBOARD_NAME)
    return root / DASHBOARD_NAME


def write_json_sidecar(root: Path, progress: dict[str, Any]) -> Path:
    """The same numbers as machine-readable JSON, for anything that wants them."""
    path = root / "dashboard.json"
    path.write_text(json.dumps(progress, indent=2), encoding="utf-8")
    return path
