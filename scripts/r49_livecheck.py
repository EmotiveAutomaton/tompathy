"""TP287 stream verification utilities. No model, study launcher or serving switch."""

import base64
import json
import math
import secrets
import time

import numpy as np
from r49_rays import SIZES

PATH = "/v1/hud/stream"
PREFIX = b"event: hud-frame\ndata: "
TOLERANCE = 1e-12


def delta(left, right):
    """Maximum absolute numeric change. A change to any other field fails equality."""
    if isinstance(left, dict) and isinstance(right, dict):
        if left.keys() != right.keys():
            return math.inf
        return max((delta(v, right[k]) for k, v in left.items()), default=0.0)
    if isinstance(left, list) and isinstance(right, list):
        if len(left) != len(right):
            return math.inf
        return max((delta(a, b) for a, b in zip(left, right, strict=True)), default=0.0)
    if type(left) in (int, float) and type(right) in (int, float):
        if not math.isfinite(left) or not math.isfinite(right):
            raise ValueError("invalid event value")
        return abs(left - right)
    return 0.0 if type(left) is type(right) and left == right else math.inf


def vector(values, shape, *, probability=False):
    a = np.asarray(values)
    if a.shape != shape or a.dtype.kind not in "fiu" or not np.isfinite(a).all():
        raise ValueError("invalid state")
    if probability and (np.any(a < 0) or abs(float(a.sum()) - 1.0) > TOLERANCE):
        raise ValueError("invalid direction masses")


def validate(item, end, reader, route, k, has_words):
    if (
        route not in ("discrete", "continuous")
        or k not in SIZES
        or len(reader) != 64
        or item.get("kind") != "TP287 research"
        or item.get("reader") != reader
        or item.get("route") != route
        or item.get("endMs") != end
        or not isinstance(item.get("countermove"), str)
        or not item["countermove"].strip()
        or not isinstance(item.get("needs"), dict)
        or not item["needs"]
        or item.get("textUpdated") is not has_words
    ):
        raise ValueError("wrong time, reader or output")
    bytes.fromhex(reader)
    vector(item["voice"], (k,), probability=route == "discrete")
    if has_words or item.get("text") is not None:
        vector(item.get("text"), (k,), probability=route == "discrete")
    vector(item["polar"], (k, 2))
    vector(list(item["needs"].values()), (len(item["needs"]),))
    delta(item, item)


def request(client, fmt, frames, start=0, session=None, finish=True):
    """A local in-memory ASGI request. Time through receipt of the entire response."""
    from fastapi.testclient import TestClient

    if not isinstance(client, TestClient) or client.base_url.host not in (
        "127.0.0.1",
        "::1",
    ):
        raise ValueError("requires local test transport")
    payload = {
        "format": fmt,
        "frames": frames,
        "rate": 16000,
        "startMs": start,
        "finish": finish,
        "session": session,
    }
    begin = time.perf_counter_ns()
    response = client.post(PATH, json=payload, follow_redirects=False)
    raw = response.content
    elapsed = time.perf_counter_ns() - begin
    if response.status_code != 200 or not response.headers.get(
        "content-type", ""
    ).startswith("text/event-stream"):
        raise ValueError("invalid stream response")
    parts = raw.split(b"\n\n")
    if (
        len(parts) != len(frames) + 1
        or parts[-1]
        or not all(p.startswith(PREFIX) for p in parts[:-1])
    ):
        raise ValueError("incomplete event sequence")
    return [json.loads(p[len(PREFIX) :]) for p in parts[:-1]], elapsed


def perturb(frames, cut, fmt):
    """Replace both modalities strictly after the prefix. Do not mutate the inputs."""
    if not 0 < cut < len(frames) or fmt not in ("s16le", "f32le"):
        raise ValueError("wrong boundary or format")
    amp = np.sin(2 * np.pi * 193 * np.arange(4000) / 16000) * 0.19
    signal = (
        amp.astype("<f4") if fmt == "f32le" else np.round(amp * 32768).astype("<i2")
    )
    changed = base64.b64encode(signal.tobytes()).decode("ascii")
    return frames[:cut] + [
        {"pcm": changed, "words": [{"endMs": 250 * (j + 1), "word": "reconsider"}]}
        for j in range(cut, len(frames))
    ]


def replay(client, fmt, frames, cut, reader, route, k, check):
    """Compare fresh streams with identical prefixes. Only first-pass singletons are timed."""
    changed = perturb(frames, cut, fmt)

    def incremental():
        sid = secrets.token_hex(16)
        output, durations = [], []
        for j, row in enumerate(frames):
            check()
            block, ns = request(client, fmt, [row], 250 * j, sid, j + 1 == len(frames))
            output.extend(block)
            durations.append(ns)
        return output, durations

    first, ns = incremental()
    duplicate, _ = incremental()
    check()
    batch, _ = request(client, fmt, frames)
    altered, _ = request(client, fmt, changed)
    for events, source in (
        (first, frames),
        (duplicate, frames),
        (batch, frames),
        (altered, changed),
    ):
        for j, (item, row) in enumerate(zip(events, source, strict=True)):
            validate(item, 250 * (j + 1), reader, route, k, bool(row["words"]))
    values = [
        delta(first, duplicate),
        delta(first, batch),
        delta(batch[:cut], altered[:cut]),
    ]
    if not np.isfinite(values).all() or max(values) > TOLERANCE:
        raise ValueError("noncausal or irreproducible output")
    if (
        delta([r["voice"] for r in batch[cut:]], [r["voice"] for r in altered[cut:]])
        <= TOLERANCE
    ):
        raise ValueError("no response to changed suffix")
    return {
        "ns": np.array(ns, dtype=np.int64),
        "words": np.array([bool(row["words"]) for row in frames]),
        "cut": cut,
        "errors": np.array(values),
    }


def summary(ns, words, errors, source):
    """Describe the two timings separately. Qualification requires a verified real run."""
    shape = {"seamless": (391, 20), "microphone": (100, 12)}[source]
    if (
        ns.shape != shape
        or ns.dtype.kind not in "iu"
        or (ns <= 0).any()
        or words.shape != shape
        or words.dtype.kind != "b"
        or not words.any()
        or (source == "microphone" and not words.all())
        or errors.shape != (shape[0], 3)
        or not np.isfinite(errors).all()
        or (errors < 0).any()
        or errors.max() > TOLERANCE
    ):
        raise ValueError("incomplete timing sample or invalid causality evidence")

    def describe(values):
        med, high = np.percentile(values, [50, 95])
        return {
            "frames": values.size,
            "medianMs": float(med / 1e6),
            "p95Ms": float(high / 1e6),
            "maxMs": float(values.max() / 1e6),
            "atOrOver50": int((values >= 50_000_000).sum()),
        }

    return {
        "source": source,
        "maximumDifference": float(errors.max()),
        "all": describe(ns),
        "withWords": describe(ns[words]),
    }
