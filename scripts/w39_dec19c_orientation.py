"""TP225. Varimax against independent rotations of exactly the same training spaces."""

import time
from collections import defaultdict

import numpy as np
import word_table_lane as lane
from w39_dec19c import artifact, digest
from w39_dec19c_data import SOURCES, tapped
from w39_dec19c_geometry import match, progress

WIDTHS = (2, 3, 4, 6, 8, 10, 14, 20, 32)
VIEWS = {"TP225-orientation": 1, "TP225-orientation-control": 2}


def orthogonal(rng, k):
    q, r = np.linalg.qr(rng.normal(size=(k, k)))
    return q * np.where(np.diag(r) < 0, -1.0, 1.0)


def rotate(basis, initial, check):
    # Orthogonal varimax on encoder loadings. No Kaiser normalization.
    v = basis.T
    q = initial
    value = 0.0
    for i in range(250):
        if i % 10 == 0:
            check()
        a = v @ q
        u, s, vt = np.linalg.svd(
            v.T @ (a**3 - a * np.mean(a * a, axis=0)), full_matrices=False
        )
        q = u @ vt
        now = float(s.sum())
        if now <= value * (1 + 1e-8):
            break
        value = now
    out = q.T @ basis
    np.testing.assert_allclose(out @ out.T, np.eye(len(out)), atol=1e-9)
    return out, i + 1


def fixture():
    rng = np.random.default_rng(192253)
    x = np.eye(10)[:4]
    basis = orthogonal(rng, 4) @ x
    fitted, _ = rotate(basis, orthogonal(rng, 4), lambda: None)
    assert min(match(fitted, x, "PCA")) > 0.999
    np.testing.assert_allclose(fitted.T @ fitted, x.T @ x, atol=1e-9)
    a = np.eye(8)[:4]
    b = np.eye(8)[4:]
    assert max(match(a, b, "PCA")) == 0.0
    return True


def axes(x):
    y = x.astype(np.float64)
    mu = y.mean(0)
    y -= mu
    return np.linalg.eigh(y.T @ y)[1][:, -32:][:, ::-1].T.copy(), mu


def evaluate(x, g, fold, seed, check):
    dev = (g % 5 != fold) & (g // 5 % 5 == 0)
    train = (g % 5 != fold) & ~dev
    assert not set(g[dev]) & set(g[train])
    basis, mu = axes(x[train])
    halves = [axes(x[train & (g // 25 % 2 == j)])[0] for j in range(2)]
    test = x[dev] - mu
    den = float(np.sum(test * test))
    rows = []
    for k in WIDTHS:
        check()
        a, b = [h[:k] for h in halves]
        common = float(np.square(a @ b.T).sum() / k)
        rawmatch = match(a, b, "PCA")
        candidate = basis[:k]
        native = float(np.square(test @ candidate.T).sum() / den)
        rotated = []
        random = []
        steps = []
        for i in range(8):
            rng = np.random.default_rng([192255, seed, fold, k, i])
            qa, qb, qc = [orthogonal(rng, k) for _ in range(3)]
            random.append(match(qa.T @ a, qb.T @ b, "PCA"))
            left, it = rotate(a, qa, check)
            right, jt = rotate(b, qb, check)
            testbasis, kt = rotate(candidate, qc, check)
            recovered = float(np.square(test @ testbasis.T).sum() / den)
            assert abs(native - recovered) < 1e-9
            rotated.append(match(left, right, "PCA"))
            steps.extend([it, jt, kt])
        rows.append(
            {
                "k": k,
                "native": native,
                "overlap": common,
                "pca": rawmatch,
                "random": random,
                "rotated": rotated,
                "steps": steps,
            }
        )
    return rows


def rollup(by):
    summary = defaultdict(list)
    for (source, _), rows in by.items():
        assert [r["k"] for r in rows] == list(WIDTHS)
        for r in rows:
            k = r["k"]
            assert np.shape(r["rotated"]) == np.shape(r["random"]) == (8, k)
            assert len(r["pca"]) == k and len(r["steps"]) == 24
            summary[source, k].append(
                [
                    r["native"],
                    r["overlap"],
                    float(np.median(r["pca"])),
                    float(np.median(r["random"], axis=1).mean()),
                    float(np.median(r["rotated"], axis=1).mean()),
                    float(np.min(r["rotated"])),
                    int(np.sum(np.array(r["steps"]) == 250)),
                ]
            )
    return [
        [src, k, *np.mean(v, axis=0)[:-1].tolist(), sum(row[-1] for row in v)]
        for (src, k), v in sorted(summary.items())
    ]


def run(w, name, dest, check):
    assert fixture()
    by = {}
    index = []
    pilots = []
    for j in range(3):
        check()
        tic = time.monotonic()
        path = dest / f"pilot-{j}.json"
        artifact(
            path,
            digest([name, "pilot", j]),
            lambda j=j: evaluate(
                np.random.default_rng(192258 + j).normal(size=(640, 48)),
                np.arange(640),
                j,
                12,
                check,
            ),
        )
        pilots.append([lane.pin(path), time.monotonic() - tic])
    for i, src in enumerate(SOURCES):
        data, groups = tapped(w, src, check, VIEWS[name])
        bind = [lane.pin(__file__), name, src, digest(groups.tolist())]
        for fold in range(5):
            check()
            path = dest / f"{src}-{fold}.json"
            rows = artifact(
                path,
                digest([*bind, fold]),
                lambda x=data, g=groups, f=fold, i=i: evaluate(x, g, f, i, check),
            )
            index.append([src, fold, bind[-1], lane.pin(path)])
            by[src, fold] = rows
            progress(
                dest / "progress.json",
                {"at": lane.now(), "saved": len(index), "total": 10},
                check,
            )
    progress(dest / "index.json", index, check)
    return {
        "index": lane.pin(dest / "index.json"),
        "rows": rollup(by),
        "outerRead": False,
        "pilots": pilots,
        "view": VIEWS[name],
        "fits": 2160,
        "columns": [
            "archive",
            "width",
            "development R2",
            "overlap",
            "PCA match",
            "random match",
            "varimax match",
            "mean weakest",
            "at iteration limit",
        ],
    }


def audit(path, z, code):
    p = path / "index.json"
    assert lane.pin(p) == z["index"] and not z["outerRead"]
    by = {}
    for src, f, groups, h in lane.read(p):
        assert src in SOURCES and f in range(5)
        q = path / f"{src}-{f}.json"
        assert lane.pin(q) == h
        stored = lane.read(q)
        assert stored["key"] == digest([code, path.name, src, groups, f])
        assert stored["pin"] == digest(stored["value"])
        by[src, f] = stored["value"]
    assert len(by) == 10 and rollup(by) == z["rows"] and len(z["pilots"]) == 3
    for j, (h, _) in enumerate(z["pilots"]):
        assert lane.pin(path / f"pilot-{j}.json") == h
    return {"folds": len(by), "index": z["index"], "pilots": 3}
