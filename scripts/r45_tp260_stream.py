"""Time authenticated, synthetic HUD requests on W without opening a listening port."""

import base64
import hashlib
import json
import secrets
import time
from pathlib import Path

import numpy as np
import word_table_lane as lane
from fastapi.testclient import TestClient
from r45_lock import seed

HOST = "W"
NEEDS = ("TP260-cal",)
PINS = {
    "app": "93313aaebb750ef67b567331c49cef0758e7851e0844b8d0b3856f525603dc7f",
    "r45_endpoint": "79975d83f68a40f9b74f5e91b18b85b5c1f5be584a47c263b068b8886df68c28",
    "r45_voice": "7ed254d9d5761abeb37911739985e2e7abe2b563680effc32b797cc444517a08",
}
FORMATS = ("s16le", "f32le")


def client():
    from tompathy_engine.serve import app, r45_endpoint, r45_voice

    for mod in (app, r45_endpoint, r45_voice):
        p = Path(mod.__file__)
        assert lane.pin(p) == PINS[p.stem]
    token = secrets.token_hex(32)
    origin = "http://127.0.0.1:8360"
    return TestClient(
        app.create_app(token=token, research_hud=True),
        base_url=origin,
        client=("127.0.0.1", 1100),
        headers={"Origin": origin, "Authorization": "Bearer " + token},
    )


def signals(i):
    fmt = FORMATS[i % 2]
    rng = np.random.default_rng(seed(f"TP260:stream:sequences:{i}"))
    cut = int(rng.integers(1, 12))

    def make(j, word):
        data = rng.uniform(-0.08, 0.08, 4000)
        signal = (
            data.astype("<f4")
            if fmt == "f32le"
            else np.rint(data * 32768).astype("<i2")
        )
        return {
            "pcm": base64.b64encode(signal.tobytes()).decode("ascii"),
            "words": [{"word": word, "endMs": 250 * (j + 1)}],
        }

    first = [make(j, ("um", "yes", "try")[j % 3]) for j in range(12)]
    second = first[:cut] + [make(j, "stuck") for j in range(cut, 12)]
    return fmt, first, second, cut


def post(c, fmt, frames, start=0, **kwargs):
    payload = {"rate": 16000, "format": fmt, "frames": frames, **kwargs}
    t = time.perf_counter_ns()
    response = c.post("/v1/hud/stream", json=payload)
    raw = response.content
    ms = (time.perf_counter_ns() - t) * 1e-6
    assert response.status_code == 200 and response.headers["content-type"].startswith(
        "text/event-stream"
    )
    events = raw.split(b"\n\n")
    assert len(events) == len(frames) + 1 and not events.pop()
    for j, event in enumerate(events):
        prefix = b"event: hud-frame\ndata: "
        assert event.startswith(prefix)
        data = json.loads(event[len(prefix) :])
        assert data["endMs"] == start + 250 * (j + 1) and len(data["voice26"]) == 26
    return [v + b"\n\n" for v in events], ms


def incremental(c, fmt, frames, session):
    events = []
    times = []
    for j, frame in enumerate(frames):
        part, ms = post(
            c,
            fmt,
            [frame],
            250 * j,
            session=f"{session:032x}",
            startMs=250 * j,
            finish=j + 1 == len(frames),
        )
        events.extend(part)
        times.append(ms)
    return events, times


def fixture():
    with client() as c:
        for i in range(2):
            fmt, a, b, _ = signals(200 + i)
            first, _ = incremental(c, fmt, a[:2], i)
            replay, _ = post(c, fmt, a[:2])
            assert first == replay
            other, _ = post(c, fmt, b)
            assert first[0] == other[0] and first[0] != first[1]


def run(w, root, check):
    assert (
        lane.read(root / "results/TP260-cal.json")["result"]["operator"]
        == PINS["r45_voice"]
    )
    assert lane.pin(Path(__file__).with_name("r45_voice.py")) == PINS["r45_voice"]
    check()
    fixture()
    timings = []
    cuts = []
    digests = []
    mismatch = np.zeros(4, dtype=int)
    with client() as c:
        for i in (100, 101):
            fmt, x, _, _ = signals(i)
            incremental(c, fmt, x, i)
        for i in range(100):
            check()
            fmt, x, other, cut = signals(i)
            baseline, ms = incremental(c, fmt, x, 2 * i + 1000)
            duplicate, _ = incremental(c, fmt, x, 2 * i + 1001)
            batch, _ = post(c, fmt, x)
            changed, _ = post(c, fmt, other)
            mismatch += [
                baseline != duplicate,
                baseline != batch,
                batch[:cut] != changed[:cut],
                batch[cut:] == changed[cut:],
            ]
            timings.append(ms)
            cuts.append(cut)
            digests.append(
                [
                    hashlib.sha256(b"".join(q)).hexdigest()
                    for q in (baseline, duplicate, batch, changed)
                ]
            )
    check()
    x = np.asarray(timings)
    assert x.shape == (100, 12) and np.isfinite(x).all() and x.min() > 0
    out = root / "TP260-stream-replay.npz"
    assert not out.exists()
    part = out.with_suffix(".part")
    with part.open("xb") as f:
        np.savez(f, ms=x, cuts=cuts, digests=digests)
    part.replace(out)
    rng = np.random.default_rng(seed("TP260:stream:p95"))
    draws = np.percentile(x[rng.integers(100, size=(2000, 100))], 95, axis=(1, 2))
    return {
        "eligible": bool(not mismatch.any()),
        "description": True,
        "sessions": 100,
        "frames": 1200,
        "errors": dict(
            zip(("repeat", "batch", "prefix", "unchangedSuffix"), mismatch.tolist())
        ),
        "ms": {
            k: np.percentile(v, [50, 95, 99]).tolist()
            for k, v in zip((*FORMATS, "pooled"), (x[::2], x[1::2], x))
        },
        "p95Interval": np.percentile(draws, [2.5, 97.5]).tolist(),
        "sourcePins": PINS,
        "pin": lane.pin(out),
        "draws": len(draws),
        "scope": "In-process authenticated synthetic requests through final bytes only. No learned latency or human specificity.",
    }
