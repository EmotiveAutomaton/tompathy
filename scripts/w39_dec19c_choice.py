"""W. Exposed CoAuthor replay, literal retention and writer-by-task refits."""

import time

import numpy as np
import word_table_lane as lane
from w39_dec18b_selector import contrast, features, key, loss, means, records, study
from w39_dec18b_trace import masks


def replay(w, rows):
    p = w / "cards/TP215-joint/joint.npz"
    r = lane.read(p.with_name("result.json"))
    assert r["lossPin"] == lane.pin(p)
    tr, dev, te, u, t = masks(rows)
    y = np.array([a["y"] for a in rows])[te]
    with np.load(p, allow_pickle=False) as z:
        assert z["id"].tolist() == [a["id"] for a in rows if a["fold"] == "test"]
        pred = z["predictions"]
        assert pred.shape == (1628, 4, 6) and np.allclose(np.exp(pred).sum(2), 1)
    L = loss(pred[:, 0], y) - loss(pred[:, -1], y)
    gains = [float(means(L, groups[te]).mean()) for groups in [u, t]]
    original = r["rows"][-1]
    np.testing.assert_allclose(gains, [original[2], original[5]], rtol=0, atol=1e-11)
    sizes = [len(set(u[x])) for x in [tr, dev, te]]
    import json

    with (w / "cards/TP215-bind/menus.jsonl").open("rb") as stream:
        full = {(r["user"], r["fold"]) for r in map(json.loads, stream)}
    enrolled = [
        sum(k == label for _, k in full) for label in ("train", "calibration", "test")
    ]
    assert enrolled == [36, 12, 13] and sizes == [35, 12, 13] and len(rows) == 7334
    return {
        "rows": len(rows),
        "test": len(L),
        "split": sizes,
        "assigned": enrolled,
        "writerGain": gains[0],
        "taskGain": gains[1],
        "parent": lane.pin(p),
        "checksumOnly": True,
    }


def survival(rows):
    chosen = [r for r in rows if r["y"]]
    stats = []
    for group in ["all"] + sorted({r["action"] for r in chosen}):
        g = [r["retention"] for r in chosen if group in ("all", r["action"])]
        for step in ["5", "20", "50", "end"]:
            v = np.array([a[step] for a in g if step in a])
            if len(v) == 0:
                continue
            n = len(g)
            kept = int(sum(v >= 0.8))
            stats.append(
                [
                    group,
                    step,
                    n,
                    len(v),
                    n - len(v),
                    int(sum(v == 0)),
                    int(sum((v > 0) & (v < 1))),
                    float(v.mean()),
                    kept,
                    kept / n,
                    (kept + n - len(v)) / n,
                ]
            )
    return {
        "columns": [
            "selection",
            "clock",
            "inserted",
            "observed",
            "censored",
            "removed",
            "partial",
            "mean retained",
            "at least 80%",
            "lower",
            "upper",
        ],
        "rows": stats,
        "displayed": len(rows),
        "dismissed": len(rows) - len(chosen),
        "duplicate": sum(r["duplicate"] for r in rows),
    }


def run(w, name, dest, check):
    from w39_dec19c import artifact, digest

    rows = records(w)
    assert all(r["audit"] for r in rows)
    if name == "TP229-replay":
        return replay(w, rows)
    if name == "TP229-survival":
        return survival(rows)
    from w39_dec18b_rank import feature_table, representation

    tr, dev, te, u, t = masks(rows)
    y = np.array([r["y"] for r in rows])
    g, opt, wide = features(rows)
    h = representation(feature_table(w, check), rows)
    b = np.array([key("G72:" + s) % 5 for s in t])
    a = np.array([key("dec19c/author/" + s) % 5 for s in u])
    retained = np.array(
        [r["retention"].get("50", np.nan) if r["y"] else 0 for r in rows]
    )
    seed = digest(
        [
            lane.pin(w / "jobs/G68/done.json"),
            lane.pin(w / "cards/TP215-bind/menus.jsonl"),
            name,
        ]
    )
    P = np.full((len(rows), 4, 6), np.nan)
    parts = []
    for i in range(5):
        for j in range(5):
            check()
            fit = (a != i) & (b != j)
            target = (a == i) & (b == j)
            assert not set(u[fit]) & set(u[target]) and not set(t[fit]) & set(t[target])
            if not target.any():
                continue

            def fold(fit=fit, target=target):
                then = time.monotonic()
                ans = []
                freq = np.log((np.bincount(y[fit], minlength=6) + 1) / (fit.sum() + 6))
                ans.append(np.tile(freq, (target.sum(), 1)))
                for mode in ("ordinary", "frozen", "rich"):
                    check()
                    gate = g
                    design = opt
                    if mode == "rich":
                        design = wide
                    if mode == "frozen":
                        v = h[:, :, 3:]
                        v = (
                            0.03
                            * (v - v[fit].mean((0, 1)))
                            / v[fit].std((0, 1)).clip(0.01)
                        )
                        gate = np.c_[g, v.mean(1), v.std(1)]
                        design = np.c_[opt, v.reshape(len(opt), -1)]
                    gx = np.stack([np.zeros_like(gate), gate], axis=1).reshape(
                        len(y) * 2, -1
                    )
                    q = study(gx, (y > 0).astype(int), fit)[0][target]
                    z = study(design, (y - 1).clip(0), fit & (y > 0))[0][target]
                    ans.append(np.c_[q[:, 0], q[:, 1, None] + z])
                return {
                    "p": np.stack(ans, axis=1).tolist(),
                    "seconds": time.monotonic() - then,
                    "n": int(fit.sum()),
                }

            val = artifact(dest / f"fold-{i}-{j}.json", digest([seed, i, j]), fold)
            P[target] = val["p"]
            parts.append([i, j, int(target.sum()), val["seconds"]])
            lane.write(
                dest / "progress.json",
                {"folds": len(parts), "last": [i, j], "at": lane.now()},
            )
    assert np.isfinite(P).all() and np.allclose(np.exp(P).sum(2), 1)
    rowsout = []
    losses = np.column_stack([loss(P[:, k], y) for k in range(4)])
    for i, kind in enumerate(["frequency", "ordinary", "frozen .03", "hashed"]):
        L = losses[:, i]
        c = contrast(losses[:, 1], L, u, t, "dec19c-" + kind)
        gl = -np.where(y == 0, P[:, i, 0], np.log(-np.expm1(P[:, i, 0])))
        rowsout.append(
            [
                kind,
                float(L.mean()),
                float(gl.mean()),
                float((L - gl)[y > 0].mean()),
                c["gain"],
                *c["interval"],
                c["taskGain"],
                *c["taskInterval"],
            ]
        )
    path = dest / "oof.npz"
    np.savez(
        path, prob=np.exp(P), folds=np.c_[a, b], row=np.array([r["id"] for r in rows])
    )
    with np.load(path, allow_pickle=False) as z:
        assert np.array_equal(z["prob"], np.exp(P))
    return {
        "rows": rowsout,
        "columns": [
            "model",
            "all",
            "gate",
            "accepted",
            "writer gain",
            "lo",
            "hi",
            "task gain",
            "lo",
            "hi",
        ],
        "folds": parts,
        "rowsUsed": len(y),
        "people": len(set(u)),
        "prompts": len(set(t)),
        "forecastPin": lane.pin(path),
        "observed50": int(np.isfinite(retained).sum()),
        "historical": [
            [int(m.sum()), float((losses[m, 1] - losses[m, 2]).mean())]
            for m in (tr, dev, te)
        ],
    }
