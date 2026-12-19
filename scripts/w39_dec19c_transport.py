"""Blind transfer between archives, using saved training dictionaries and source centers."""

import time

import numpy as np
import word_table_lane as lane
from w39_dec19c import CACHE, TRANSPORT, artifact, digest
from w39_dec19c_data import SOURCES, tap_files, tapped
from w39_dec19c_geometry import cases_for, encode, match, progress


def parents(name):
    assert name in TRANSPORT
    if name == TRANSPORT[0]:
        return [(182, "TP225-masked"), (186, "TP225-mask-grid")]
    return [(182, "TP225-control"), (192, "TP225-control-grid")]


def refs(w, name):
    assert fixture()
    files = tap_files(w)
    for n, unit in parents(name):
        receipt = lane.read(w / CACHE / f"W{n}.json")
        assert receipt["state"]["released"] and not receipt["state"]["native"]
        item = receipt["results"][unit]
        base = f"cards/{unit}/"
        assert lane.pin(w / base / "result.json") == item["pin"]
        assert item["value"]["outerRead"] is False
        pin = lane.pin(w / base / "index.json")
        assert pin == item["value"]["index"]
        if n == 182:
            assert lane.read(w / CACHE / "182-check.json")["checks"][unit] == [280, pin]
        else:
            assert lane.read(w / CACHE / f"{n}-geometry-check.json")["pin"] == pin
        files.extend([base + "index.json", base + "result.json"])
    return files


def dictionary(path, pin):
    # The input index pins every array. The earlier development summary is used only for checks.
    assert lane.pin(path) == pin
    with np.load(path, allow_pickle=False) as z:
        c, mu = z["c"], z["mu"]
    assert np.isfinite(c).all() and np.isfinite(mu).all()
    return c, mu


def transport(x, local, remote, method):
    c, mu = local
    other, src_mu = remote
    assert c.shape == other.shape and mu.shape == src_mu.shape
    den = float(np.sum((x - mu) ** 2))
    assert den > 0

    def score(basis, center):
        v = x - center
        return 1 - float(np.sum((v - encode(v, basis, method) @ basis) ** 2)) / den

    own = score(c, mu)
    foreign = score(other, src_mu)
    centered = score(other, mu)
    matches = match(c, other, method)
    return [
        own,
        foreign,
        centered,
        foreign - own,
        centered - own,
        float(np.median(matches)),
        float(np.min(matches)),
    ]


def fixture():
    x = np.array([[1.0, 0, 0], [-1.0, 0, 0], [0, 1.0, 0], [0, -1.0, 0]])
    basis = np.eye(3)[:2]
    local = basis, np.zeros(3)
    rotated = np.array([[1.0, 1.0], [1.0, -1.0]]) * np.sqrt(0.5) @ basis
    out = transport(x, local, (rotated, np.array([0.0, 0.0, 2.0])), "PCA")
    np.testing.assert_allclose(
        out, [1, -3, 1, -4, 0, np.sqrt(0.5), np.sqrt(0.5)], atol=1e-7
    )
    for method in ("hard", "simplex", "cone", "PCA"):
        v = transport(x, local, (basis[::-1], local[1]), method)
        np.testing.assert_allclose(v[3:], [0.0, 0.0, 1.0, 1.0], atol=1e-6)
    return True


def run(w, name, dest, check):
    import psutil

    assert fixture() and len(SOURCES) == 2
    view = 1 if name == TRANSPORT[0] else 2
    data = {s: tapped(w, s, check, view) for s in SOURCES}
    cases = {}
    for _, unit in parents(name):
        home = w / "cards" / unit
        idx = lane.read(home / "index.json")
        assert lane.pin(home / "index.json") == lane.read(home / "result.json")["index"]
        pins = dict(idx)
        assert len(pins) == len(idx) == 2 * len(cases_for(unit))
        for k, f, s, kind in cases_for(unit):
            tag = f"{kind}-{k}-{f}-{s}"
            assert tag not in cases
            cases[tag] = (
                k,
                f,
                s,
                kind,
                home,
                [pins[f"{src}-{tag}"] for src in SOURCES],
            )
    assert len(cases) == 1125
    guard = digest(
        [
            lane.pin(__file__),
            name,
            [lane.pin(w / "cards" / j / "index.json") for _, j in parents(name)],
        ]
    )

    def score(tag):
        k, f, _, method, home, pins = cases[tag]
        basis = [
            dictionary(home / f"{src}-{tag}.npz", pin)
            for src, pin in zip(SOURCES, pins, strict=True)
        ]
        assert all(b[0].shape == (k, 384) for b in basis)
        scores = []
        for j, src in enumerate(SOURCES):
            check()
            x, g = data[src]
            dev = (g % 5 != f) & (g // 5 % 5 == 0)
            train = (g % 5 != f) & ~dev
            assert not set(g[train]) & set(g[dev])
            np.testing.assert_allclose(basis[j][1], x[train].mean(0), atol=1e-6)
            scores.append(transport(x[dev], basis[j], basis[1 - j], method))
        return scores

    aggregate = {}
    index = []
    pilot = []
    # Three excluded dry transformations on synthetic inputs.
    for i in range(3):
        check()
        tic = time.monotonic()
        rng = np.random.default_rng(192260 + i)
        simulated = rng.normal(size=(1120, 384)).astype("f")
        a, b = rng.normal(size=(2, 32, 384)).astype("f")
        zero = np.zeros(384, dtype="f")
        artifact(
            dest / f"pilot-{i}.json",
            digest([guard, "pilot", i]),
            lambda x=simulated, a=a, b=b, z=zero: transport(
                x, (a, z), (b, z), "simplex"
            ),
        )
        pilot.append(time.monotonic() - tic)
    for j, (tag, (k, f, s, method, _, _)) in enumerate(cases.items()):
        check()
        path = dest / (tag + ".json")
        scores = artifact(path, digest([guard, tag]), lambda tag=tag: score(tag))
        index.append([tag, lane.pin(path)])
        for src, values in zip(SOURCES, scores, strict=True):
            aggregate.setdefault((src, k, method), []).append(values)
        if j % 10 == 0 or j + 1 == len(cases):
            progress(
                dest / "progress.json",
                {
                    "at": lane.now(),
                    "saved": j + 1,
                    "total": len(cases),
                    "peakBytes": psutil.Process().memory_info().rss,
                },
                check,
            )
    progress(dest / "index.json", index, check)
    rows = [
        [*key, len(values), *np.mean(values, axis=0).tolist()]
        for key, values in sorted(aggregate.items())
    ]
    return {
        "rows": rows,
        "columns": [
            "target",
            "K",
            "method",
            "paired fits",
            "native R2",
            "foreign R2",
            "recentered R2",
            "strict delta",
            "recentered delta",
            "mean median cosine",
            "mean weakest cosine",
        ],
        "index": lane.pin(dest / "index.json"),
        "pairs": len(cases),
        "outerRead": False,
        "pilot": pilot,
        "view": view,
        "pilotPins": [lane.pin(dest / f"pilot-{i}.json") for i in range(3)],
    }
