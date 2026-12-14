# Stage 3: in development, no results claimed.
"""Stage 3 watch window: a tiny local server (STAGE3_SPEC_DRAFT.md §3.23). **Watch-only.**

  python scripts/stage3_watch.py [run folder] [--port 8765]

Then open http://127.0.0.1:8765 in Chrome or Edge.

* It serves the viewer page (viewer/stage3/) and, read-only, each life's ``layout.json`` and
  ``frames.jsonl`` under the run folder (default runs/stage3_devlives). A simulation writes
  those files and never reads anything back, so nothing here can reach Sage.
* It listens on 127.0.0.1 only.
* Clips: the page renders a clip from saved frames and sends it here. Each clip is stored
  as clips/clip_NNNN.webm with a sidecar clips/clip_NNNN.json (run id, commit, counts or
  not, layout, bin range, speed, the rule that chose the window, and the SHA-256 of the
  frame-file bytes it was rendered from), and one line is appended to clips/clip_log.jsonl.
  Nothing is ever overwritten or deleted.

Python standard library only.
"""

from __future__ import annotations

import hashlib
import json
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

REPO = Path(__file__).resolve().parents[1]
VIEWER = REPO / "viewer" / "stage3"
VENDOR = REPO / "viewer" / "vendor"
FRAMES = "frames.jsonl"
LAYOUT = "layout.json"
HOST = "127.0.0.1"
MAX_CLIP_BYTES = 400 * 1024 * 1024
_LOCK = threading.Lock()
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css",
         ".json": "application/json", ".jsonl": "application/x-ndjson"}


def lives(root: Path) -> dict[str, Path]:
    """Every life folder holding a frame file, keyed 'layoutNNN/lifeNN' (or the folder's own name)."""
    out = {}
    for f in sorted(root.glob("**/" + FRAMES)):
        if "clips" in f.parts:
            continue
        out[f.parent.relative_to(root).as_posix()] = f.parent
    return out


def life_info(key: str, folder: Path) -> dict:
    info = {"id": key, "bytes": (folder / FRAMES).stat().st_size, "done": (folder / "summary.json").is_file()}
    if info["done"]:
        s = json.loads((folder / "summary.json").read_text(encoding="utf-8"))
        info.update({"died": s.get("died"), "lived_windows": s.get("lived_windows"), "meals": s.get("meals")})
    with (folder / FRAMES).open("r", encoding="utf-8") as h:
        head = json.loads(h.readline() or "{}")
    info.update({"run": head.get("run"), "counts": head.get("counts")})
    return info


def sha_prefix(path: Path, n: int) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        left = n
        while left > 0:
            chunk = f.read(min(1 << 20, left))
            if not chunk:
                break
            h.update(chunk)
            left -= len(chunk)
    return h.hexdigest()


def make_handler(root: Path):
    clips = root / "clips"

    class Handler(BaseHTTPRequestHandler):
        server_version = "SageWatch/1"

        def log_message(self, fmt, *args):            # quiet
            pass

        def _send(self, code: int, body: bytes, ctype: str = "application/json") -> None:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _json(self, obj, code: int = 200) -> None:
            self._send(code, json.dumps(obj).encode("utf-8"))

        def _static(self, base: Path, rel: str) -> None:
            p = (base / rel).resolve()
            if base.resolve() not in p.parents or not p.is_file():
                return self._send(404, b"not found", "text/plain")
            self._send(200, p.read_bytes(), TYPES.get(p.suffix, "application/octet-stream"))

        def do_GET(self):  # noqa: N802
            u = urlparse(self.path)
            q = parse_qs(u.query)
            if u.path in ("/", "/index.html"):
                return self._static(VIEWER, "index.html")
            if u.path.startswith("/vendor/"):
                return self._static(VENDOR, u.path[len("/vendor/"):])
            if u.path == "/api/lives":
                return self._json([life_info(k, f) for k, f in lives(root).items()])
            if u.path == "/api/file":
                known = lives(root)
                key, name = q.get("life", [""])[0], q.get("name", [""])[0]
                if key not in known or name not in (FRAMES, LAYOUT):
                    return self._send(404, b"not found", "text/plain")
                path = known[key] / name
                if name == LAYOUT:
                    return self._send(200, path.read_bytes(), TYPES[".json"]) if path.is_file() else \
                        self._send(404, b"no layout yet", "text/plain")
                start = int(q.get("from", ["0"])[0])
                with path.open("rb") as h:
                    h.seek(start)
                    data = h.read()
                cut = data.rfind(b"\n") + 1               # complete lines only (the file may be growing)
                return self._send(200, data[:cut], TYPES[".jsonl"])
            if u.path == "/api/clips":
                log = clips / "clip_log.jsonl"
                rows = [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines()] if log.is_file() else []
                return self._json(rows)
            return self._send(404, b"not found", "text/plain")

        def do_POST(self):  # noqa: N802
            u = urlparse(self.path)
            if u.path != "/api/clip":
                return self._send(404, b"not found", "text/plain")
            n = int(self.headers.get("Content-Length", "0"))
            if n <= 0 or n > MAX_CLIP_BYTES:
                return self._json({"error": "bad clip size"}, 400)
            try:
                meta = json.loads(unquote(self.headers.get("X-Clip-Meta", "%7B%7D")))   # URI-encoded JSON
            except json.JSONDecodeError:
                return self._json({"error": "bad clip label"}, 400)
            known = lives(root)
            key = meta.get("life")
            if key not in known:
                return self._json({"error": "unknown life"}, 400)
            body = self.rfile.read(n)
            frames = known[key] / FRAMES
            used = int(meta.get("frame_bytes", 0))
            with _LOCK:
                clips.mkdir(parents=True, exist_ok=True)
                k = 1
                while (clips / f"clip_{k:04d}.webm").exists() or (clips / f"clip_{k:04d}.json").exists():
                    k += 1
                cid = f"clip_{k:04d}"
                side = dict(meta, clip_id=cid, video=f"{cid}.webm", video_bytes=len(body),
                            video_sha256=hashlib.sha256(body).hexdigest(), frame_file=f"{key}/{FRAMES}",
                            frame_file_bytes_used=used, frame_file_sha256_of_bytes_used=sha_prefix(frames, used),
                            saved=time.strftime("%Y-%m-%d %H:%M:%S"),
                            note="Rendered from saved frames by the watch window; one continuous render, no editing.")
                with (clips / f"{cid}.webm").open("xb") as h:      # "x": never overwrite
                    h.write(body)
                with (clips / f"{cid}.json").open("x", encoding="utf-8") as h:
                    h.write(json.dumps(side, indent=1))
                with (clips / "clip_log.jsonl").open("a", encoding="utf-8") as h:
                    h.write(json.dumps(side) + "\n")
            return self._json({"clip_id": cid, "saved_to": str(clips / f"{cid}.webm")})

    return Handler


def main(argv: list[str]) -> None:
    port = 8765
    if "--port" in argv:
        i = argv.index("--port")
        port = int(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    root = Path(argv[0]).resolve() if argv else (REPO / "runs" / "stage3_devlives").resolve()
    if not root.is_dir():
        raise SystemExit(f"no run folder at {root}")
    httpd = ThreadingHTTPServer((HOST, port), make_handler(root))
    print(f"Sage watch window: open http://{HOST}:{port} in Chrome or Edge")
    print(f"reading lives under {root} (read-only); clips go to {root / 'clips'}")
    print("Ctrl+C stops the window; it never affects a run.")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main(sys.argv[1:])
