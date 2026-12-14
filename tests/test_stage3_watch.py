# Stage 3: in development, no results claimed.
"""The Stage 3 watch server (scripts/stage3_watch.py): localhost only, reads frames as complete
lines, refuses anything outside a known life's two files, and stores clips without ever
overwriting one, each with its sidecar and a log line."""

from __future__ import annotations

import json
import sys
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote

import pytest

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent / "scripts"))

import stage3_watch as sw  # noqa: E402


@pytest.fixture
def server(tmp_path):
    life = tmp_path / "layout101" / "life00"
    life.mkdir(parents=True)
    (life / sw.LAYOUT).write_text(json.dumps({"points": [[0, 0, 0]]}))
    (life / sw.FRAMES).write_text(json.dumps({"type": "header", "run": "r", "counts": False}) + "\n" +
                                  json.dumps({"b": 10}) + "\n" + '{"b": 2')          # last line incomplete
    httpd = ThreadingHTTPServer((sw.HOST, 0), sw.make_handler(tmp_path))
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    yield f"http://{sw.HOST}:{httpd.server_address[1]}", tmp_path
    httpd.shutdown()


def _get(url):
    with urllib.request.urlopen(url) as r:
        return r.read()


def _post(url, body, meta):
    req = urllib.request.Request(url, data=body, method="POST",
                                 headers={"X-Clip-Meta": quote(json.dumps(meta))})
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())


def test_reads_lives_and_complete_lines_only(server):
    base, _ = server
    lives = json.loads(_get(base + "/api/lives"))
    assert [x["id"] for x in lives] == ["layout101/life00"] and lives[0]["counts"] is False
    data = _get(base + "/api/file?life=layout101/life00&name=frames.jsonl").decode()
    assert data.endswith("\n") and '{"b": 2' not in data
    n = len(data.encode())
    assert _get(base + f"/api/file?life=layout101/life00&name=frames.jsonl&from={n}") == b""
    for bad in ("/api/file?life=../x&name=frames.jsonl", "/api/file?life=layout101/life00&name=config.json",
                "/vendor/../../tests/test_stage3_watch.py"):
        with pytest.raises(urllib.error.HTTPError):
            _get(base + bad)


def test_clips_are_never_overwritten(server):
    base, root = server
    meta = {"life": "layout101/life00", "rule": "last60", "label": "r · bins 0–10", "frame_bytes": 10}
    a = _post(base + "/api/clip", b"one", meta)
    b = _post(base + "/api/clip", b"two", meta)
    assert (a["clip_id"], b["clip_id"]) == ("clip_0001", "clip_0002")
    clips = root / "clips"
    assert (clips / "clip_0001.webm").read_bytes() == b"one" and (clips / "clip_0002.webm").read_bytes() == b"two"
    side = json.loads((clips / "clip_0001.json").read_text(encoding="utf-8"))
    assert side["label"] == meta["label"] and side["frame_file_bytes_used"] == 10
    assert len(side["frame_file_sha256_of_bytes_used"]) == 64
    log = (clips / "clip_log.jsonl").read_text(encoding="utf-8").splitlines()
    assert [json.loads(x)["clip_id"] for x in log] == ["clip_0001", "clip_0002"]
    with pytest.raises(urllib.error.HTTPError):
        _post(base + "/api/clip", b"x", dict(meta, life="nope"))


def test_server_binds_localhost_only():
    assert sw.HOST == "127.0.0.1"
