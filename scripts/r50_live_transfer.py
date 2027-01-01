"""Separate clock for the acoustic student. Never present a teacher as real time."""

import base64
import secrets
from time import perf_counter_ns

import numpy as np
import word_table_lane as lane
from fastapi.testclient import TestClient
from r46_features import batchwrite
from r49_student import TEMPERATURE, fit, predict
from r50_clock import signal, unpack
from r50_diagnostics import inputs, signed
from r50_dual_score import authenticated, intervals, metrics, roles
from r50_fit import clips, source
from r50_lock import seed
from r50_speech import receipt
from scipy.special import softmax
from tompathy_engine.serve.app import create_app
from tompathy_engine.serve.r45_voice import NAMES
from tompathy_engine.serve.r45_voice import Stream as Acoustic
from undertoms import PRISM, PROMPTS, Stream
from undertoms.trajectory import Trajectory


def set_progress(out, step, done, total):
    lane.write(
        out / "progress.json",
        {"unit": "TP293-live", "step": step, "done": done, "total": total},
    )


def bank(root, table, check):
    previous = root.parents[1] / "r49/dec30a"
    info = receipt(previous, "TP287-extract")
    assert list(NAMES) == info["names"] and info["acoustic"] == 250
    inventory = previous / "wave125/seamless/index.json"
    assert lane.pin(inventory) == info["panels"]["seamless"]["index"]
    earlier, _ = inputs(root)
    verified = signed(root, 9, "TP292-search", earlier["parent"])
    history = source(
        root, "seamless", verified["panels"]["seamless"], lane.read(inventory), check
    )
    idx = table["eligible"]
    stop = table["closed"][idx]
    keys = table["keys"][idx]
    assert np.all(stop > keys[:, 2]) and np.all(
        stop * 4000 + 16 <= table["endSample"][idx]
    )
    by = {}
    for n, i in enumerate(keys[:, 0]):
        by.setdefault(int(i), []).append(n)
    features = np.full((len(keys), 44), np.nan)
    for i, raw in clips(history, by, check):
        take = by[i]
        closing = stop[take] - 1
        current = raw[closing, 6144:].astype(float)
        lag = raw[np.maximum(closing - 1, 0), 6144:].astype(float)
        features[take] = np.c_[current, current - lag]
    assert features.shape == (4982, 44) and np.isfinite(features).all()
    return features, table["groups"][idx], table["folds"][idx]


def train(root, out, table, check):
    set_progress(out, "signed acoustic inputs", 0, 1)
    x, g, f = bank(root, table, check)
    rows = []
    model = None
    pins = []
    for k in (10, 13):
        loss = np.full((len(g), 2, 2), np.nan)
        for j in range(5):
            check()
            tr, te = roles(f, j)
            with np.load(root / f"jan01a-w15/teacher-{j}.npz", allow_pickle=False) as z:
                y = z[f"prefix{k}"][:, k : 2 * k]
            mu = x[tr].mean(0)
            std = x[tr].std(0).clip(1e-6)
            a = (x - mu) / std
            trained = fit(a[tr], y[tr], g[tr], "discrete", check)
            ref, head = predict(trained, a[te], "discrete")
            center = mu + trained["center"] * std
            weights = trained["coef"] / TEMPERATURE
            bias = trained["offset"] / TEMPERATURE
            assert np.allclose(
                softmax(((x[te] - center) / std) @ weights + bias, axis=1),
                head,
                atol=1e-12,
                rtol=0,
            )
            if k == 10 and j == 0:
                model = Trajectory(center, std, weights, bias)
            loss[te] = np.stack([metrics(y[te], p) for p in (ref, head)], axis=1)
            path = out / f"live-{k}-{j}.npz"
            batchwrite(
                path,
                center=center,
                std=std,
                weights=weights,
                bias=bias,
                reference=ref,
                forecast=head,
                held=np.flatnonzero(te),
            )
            pins.append(lane.pin(path))
            set_progress(out, "acoustic readout", j + 1 + 5 * (k == 13), 10)
        assert np.isfinite(loss).all()
        row = intervals(
            g, (loss[:, 0] - loss[:, 1]) * [1, -1], f"TP293-live:{k}:paired"
        )
        rows.append({"k": k, "loss": loss.mean(0).tolist(), "gain": row})
    output = out / "acoustic.npz"
    batchwrite(output, x=x, g=g, f=f)
    return model, {"scores": rows, "data": lane.pin(output), "heads": pins}


def compare(model, frames):
    x = np.array(
        [[a["voice26"][k] for k in NAMES[:22]] for a in frames], dtype=np.float32
    ).astype(float)
    delta = np.diff(x, axis=0, prepend=x[:1])
    z = (np.c_[x, delta] - model.center) / model.scale
    p = softmax(z @ model.weights + model.intercept, axis=1)[-4:]
    return np.r_[delta[-1], p[-1], p.max(0), np.count_nonzero(np.diff(p.argmax(1)))]


def reading(row):
    s = row["undertoms"]
    assert not s["qualified"] and s["seekingRest"] is None and s["seekingDrop"] is None
    assert tuple(s["colors"]) == PRISM and len(s["bands"]) == 6
    assert s["channelOrder"] == [f"direction-{j + 1}" for j in range(10)]
    return np.r_[s["featureDelta"], s["closing"], s["peak"], s["switches"]], s[
        "upstream"
    ] not in PROMPTS


def transport(model, out, check):
    rng = np.random.default_rng(seed("TP293-live:causal-prefix"))
    errors = []
    leaks = 0
    for i in range(391):
        if i % 5 == 0:
            check()
        if i % 25 == 0:
            set_progress(out, "causal prefixes", len(errors), 7820)
        online, base = Stream(model), Acoustic()
        frames = []
        for j in range(20):
            args = (
                signal(rng, j + i),
                16000,
                [("try", "wrong", "um", "help", "sure", "fear")[j % 6]],
            )
            live, leak = reading(unpack(online.step(*args)))
            frames.append(unpack(base.step(*args)))
            leaks += int(leak)
            errors.append(float(np.max(np.abs(live - compare(model, frames)))))
    rng = np.random.default_rng(seed("TP293-live:transport"))
    token = secrets.token_hex(32)
    app = create_app(token=token, research_hud=True)
    app.state.undertoms_trajectory = model
    routes = ("/v1/undertoms/stream", "/v1/hud/stream")
    times = []
    dropped = 0
    with TestClient(
        app,
        base_url="http://127.0.0.1:8360",
        client=("127.0.0.1", 1267),
        headers={"Authorization": "Bearer " + token},
    ) as client:
        for n in range(100):
            check()
            if not n % 10:
                set_progress(out, "authenticated CPU timing", len(times), 1000)
            sid = secrets.token_hex(16)
            for j in range(10):
                x = signal(rng, j + n)
                t = perf_counter_ns()
                sample = {
                    "pcm": base64.b64encode(x.tobytes()).decode(),
                    "words": [{"word": "step", "endMs": (j + 1) * 250}],
                }
                response = client.post(
                    routes[n % 2],
                    json={
                        "frames": [sample],
                        "startMs": j * 250,
                        "session": sid,
                        "finish": j == 9,
                        "format": "f32le",
                        "rate": 16000,
                    },
                )
                body = response.content
                if response.status_code != 200 or body.count(b"event: hud-frame") != 1:
                    times.append(perf_counter_ns() - t)
                    dropped += 1
                    continue
                row = unpack(body)
                times.append(perf_counter_ns() - t)
                _, leak = reading(row)
                leaks += int(leak)
                dropped += int(row["endMs"] != (j + 1) * 250)
    assert len(errors) == 7820 and len(times) == 1000 and np.isfinite(errors).all()
    p = out / "response.npz"
    batchwrite(p, prefix=np.array(errors), ns=np.array(times, dtype=np.int64))
    samples = np.array(times).reshape(100, 10) / 1e6
    p95 = [float(np.percentile(samples[j::2], 95)) for j in range(2)]
    passed = max(errors) <= 1e-12 and max(p95) < 50 and leaks == 0 and dropped == 0
    return {
        "maxError": max(errors),
        "prefixes": len(errors),
        "frames": len(times),
        "drops": dropped,
        "leaks": leaks,
        "routes": list(routes),
        "p95": p95,
        "median": float(np.median(samples)),
        "atLeast50": int((samples >= 50).sum()),
        "archive": lane.pin(p),
        "passed": bool(passed),
    }


def run(root, out, check):
    _, table = authenticated(root)
    model, record = train(root, out, table, check)
    return {
        "student": record,
        "transport": transport(model, out, check),
        "service": False,
        "named": False,
        "clock": "16 kHz CPU, synthetic PCM, fitted fold zero, local ASGI, no network or device capture",
    }
