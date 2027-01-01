"""Secondary reductions of frozen speech charts. No waveform decoding or refitting discovery."""

import hashlib
from collections import defaultdict
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r46_features import batchwrite
from r49_rays import lift, spa, unit
from r50_fit import centered, clips, identity, roles, source
from r50_lock import seed
from r50_outer import STUDIO, summary
from r50_speech import receipt
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_flow
from scipy.special import softmax
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

UNITS = ("TP292-ext-count", "TP292-channels", "TP292-tonic")
OBSERVED = "7702364f8e9cb0f937e634021ae9414e04737cf40733773c347891d28f488d45"
SENSITIVITY = "c87ebb36048db7b12cdde472d476170cfcea0c09913d512e1b858e25ebc0ebb0"


def signed(root, n, name, expected):
    path = root / f"jan01a-w{n:02d}"
    v = lane.read(path.with_name(path.name + "-verified.json"))
    assert (
        v["nativeExited"]
        and v["ok"]
        and v["released"]["native"] == lane.read(path / "owner.json")["native"]
    )
    row, h = v["results"][name]
    assert h == expected == lane.pin(path / "components" / (name + ".json"))
    assert row["plan"] == lane.pin(path / "plan.json") and v["plan"][
        "registration"
    ] == lane.pin(root / "STAGE1")
    return row["result"]


def inputs(root):
    data = signed(root, 11, "TP292-test", OBSERVED)
    assert data["maxP"] == 1 and data["minLower"] < 0
    assert signed(root, 12, "TP292-test", SENSITIVITY)["parent"] == OBSERVED
    return signed(root, 10, "TP292-search", data["inputs"]), data


def readfit(root, e):
    f = root / "jan01a-w10/fits" / f"{e['index']:02}.npz"
    assert lane.pin(f) == e["artifact"]
    return np.load(f, allow_pickle=False)


def progress(out, unit, done, total):
    lane.write(out / "progress.json", {"unit": unit, "done": done, "total": total})


def interval(sets, key):
    """Whole-group paired draws stratified by corpus. Each row contains sums and mass."""
    rng = np.random.default_rng(seed(key))
    blocks = []
    for sums in sets:
        if len(sums) == 0:
            continue
        w = rng.multinomial(len(sums), np.full(len(sums), 1 / len(sums)), size=2000)
        blocks.append(np.vstack([sums.sum(0), w @ sums]))
    if not blocks:
        return None
    z = sum(blocks)
    if (z[:, 0] <= 0).any():
        return None
    stat = z[:, 1:] / z[:, :1]
    return {"groups": sum(map(len, sets)), "n": int(z[0, 0]), **summary(stat)}


def sums(g, x):
    _, ix, count = np.unique(g, return_inverse=True, return_counts=True)
    return np.column_stack([count] + [np.bincount(ix, weights=v) for v in x.T])


def match(pair, rng):
    """Maximum common uniform marginals, seeded draws only within occupied cells."""
    code = pair[:, 0] * 13 + pair[:, 1]
    cap = np.bincount(code, minlength=130).reshape(10, 13)

    def screen(m):
        graph = np.zeros((25, 25), dtype=np.int64)
        graph[0, 1:11] = 13 * m
        graph[1:11, 11:24] = cap
        graph[11:24, 24] = 10 * m
        result = maximum_flow(csr_matrix(graph), 0, 24)
        if result.flow_value == 130 * m:
            return result.flow.toarray()[1:11, 11:24]

    low = 0
    high = 1 + int(min(cap.sum(0).min() // 10, cap.sum(1).min() // 13))
    while low + 1 < high:
        m = (low + high) // 2
        if screen(m) is None:
            high = m
        else:
            low = m
    if not low:
        return np.array([], dtype=int)
    need = screen(low).ravel()
    ix = np.argsort(code, kind="stable")
    offsets = np.r_[0, np.cumsum(cap.ravel())]
    result = np.sort(
        np.concatenate(
            [
                rng.choice(ix[offsets[j] : offsets[j + 1]], m, replace=False)
                for j, m in enumerate(need)
                if m
            ]
        )
    )
    assert len(result) == len(np.unique(result)) == 130 * low
    assert all(
        np.array_equal(
            np.bincount(pair[result, j], minlength=k), np.full(k, len(result) // k)
        )
        for j, k in enumerate((10, 13))
    )
    return result


def occupancy(root, out, check):
    fits, data = inputs(root)
    p = np.column_stack(np.unravel_index(np.arange(130), (10, 13)))
    assert len(match(p, np.random.default_rng(11))) == 130 and not len(
        match(p[:-1], np.random.default_rng(8))
    )
    grouped = defaultdict(list)
    counts = defaultdict(list)
    proofs = []
    for i, e in enumerate(fits["artifacts"]):
        check()
        label = e["panel"]
        path = root / "jan01a-w11/charts" / f"{i:02}.npz"
        assert lane.pin(path) == data["pins"][i]
        with readfit(root, e) as f, np.load(path, allow_pickle=False) as z:
            assert np.array_equal(f["addresses"], z["addresses"])
            x = (f["held"] - f["mu"]) / f["scale"]
            pair = np.column_stack(
                [(x @ f[k].T).argmax(1) for k in ("fixed10", "fixed13")]
            )
            pick = match(pair, np.random.default_rng(seed(f"TP292-match:{i}")))
            g = f["addresses"][pick, 2]
            a, b = z["fixed10LL"][pick], z["fixed13LL"][pick]
            values = np.column_stack([a, b, b - a])
            counts[label].append([len(pair), len(pick)])
            if len(pick):
                grouped[label].append((g, values))
            dst = out / f"match-{i:02}.npz"
            batchwrite(dst, group=g, pick=pick, pair=pair[pick], values=values)
            proofs.append(lane.pin(dst))
        progress(out, UNITS[0], i + 1, 55)
    panels = {}
    banks = {}
    for name, stats in counts.items():
        sets = grouped[name]
        bank = (
            sums(np.concatenate([g for g, v in sets]), np.vstack([v for g, v in sets]))
            if sets
            else np.zeros((0, 4))
        )
        banks[name] = bank
        panels[name] = {"sizes": stats, "held": interval([bank], "TP292-match:" + name)}
    panels["studio"] = {
        "held": interval([banks[t] for t in STUDIO], "TP292-match:studio")
    }
    return {
        "source": OBSERVED,
        "panels": panels,
        "pins": proofs,
        "terms": ["ten", "thirteen", "difference"],
    }


def labels(old, tag, extract, inventory):
    from r46_vocal import manifest, separate
    from r49_studio import LABELS, readcols, roster
    from r49_units import bank, prior
    from r49_units import source as place

    if tag == "C3b":
        drop, sig = roster(old, tag, extract)
        assert sig == [x[0] for x in inventory]
        return np.asarray(LABELS)[drop["y"]], ("surprise",)
    if tag == "C3":
        original, tables = bank(old)
        info = tables[tag]
        p = manifest(place().parent, info["proof"])("wav_manifest.csv")
        file = original / "tp273-wave13/C3.json"
        assert lane.pin(file) == prior(old, "TP287-bind")["core"][tag]["index"]
        history = lane.read(file)
        keep = separate([t[1] for t in history], info["intake"]["schemaRepeatCount"])
        rows = readcols(p, ["sha256", "emotion"])
        assert [t["sha256"] for t in rows] == [x[0] for x in history]
        names = [
            t["emotion"].strip().casefold()
            for t, k in zip(rows, keep, strict=True)
            if k
        ]
        return np.array(names), ("pain", "pleasure", "relief")
    import zipfile

    assert tag == "speech"
    from r46_bind import checked_file

    archive = checked_file("ravdess-audio-validation", "Audio_Speech_Actors_01-24.zip")
    with zipfile.ZipFile(archive) as z:
        members = sorted(
            m
            for m in z.namelist()
            if m.lower().endswith(".wav") and not Path(m).name.startswith(".")
        )
    assert len(members) == len(inventory) == 1440
    result = []
    for m, (sig, _, _) in zip(members, inventory, strict=True):
        prefix = (
            extract["operator"]
            + extract["weights"]
            + tag
            + hashlib.sha256(m.encode()).hexdigest()
        )
        assert hashlib.sha256((prefix + m).encode()).hexdigest() == sig
        result.append(
            {"08": "surprise", "02": "calm"}.get(Path(m).stem.split("-")[2], "other")
        )
    return np.array(result), ("surprise", "calm")


def probe(x, y, groups, train, test):
    assert not np.intersect1d(groups[train], groups[test]).size
    _, index, count = np.unique(groups[train], return_inverse=True, return_counts=True)
    weights = 1 / count[index]
    weights /= weights.mean()
    z = (x - x[train].mean(0)) / x[train].std(0).clip(1e-6)
    model = LogisticRegression(C=1, solver="lbfgs", max_iter=500, tol=1e-7)
    model.fit(z[train], y[train], sample_weight=weights)
    assert model.n_iter_.max() < 500
    return model.decision_function(z[test])


def category(root, out, check):
    fits, _ = inputs(root)
    prior = signed(root, 9, "TP292-search", fits["parent"])
    old = root.parents[1] / "r49/dec30a"
    extract = receipt(old, "TP287-extract")
    indexes, tables = identity(
        old,
        extract,
        receipt(old, "TP287-infoloss-audit"),
        root.parents[1] / "week-20261129",
        check,
    )
    results = {}
    files = {}
    done = 0
    for tag in ("C3b", "C3", "speech"):
        table = tables[tag]
        bank = source(root, tag, prior["panels"][tag], indexes[tag], check)
        label, names = labels(old, tag, extract, indexes[tag])
        assert len(label) == len(indexes[tag])
        truth = label[table.rows]
        tasks = {k: [] for k in names if np.any(truth == k)}
        for e in fits["artifacts"]:
            if e["panel"] != tag:
                continue
            train, _, test = roles(table, e["fold"], e["half"])
            assert not np.intersect1d(table.groups[train], table.groups[test]).size
            if e["half"] is not None:
                assert not np.intersect1d(
                    table.scripts[train], table.scripts[test]
                ).size
            keep = {
                int(table.rows[j]): j
                for j in np.flatnonzero((train | test) & (table.lengths > 0))
            }
            descriptors = [np.zeros((len(truth), 2 * k)) for k in (10, 13)]
            with readfit(root, e) as f:
                center, matrix, mean, scale, r10, r13 = (
                    f[k]
                    for k in ("center", "matrix", "mu", "scale", "fixed10", "fixed13")
                )
                for t, raw in clips(bank, keep, check):
                    j = keep[t]
                    x = (
                        ((centered(raw)[:, :3072] - center) @ matrix).astype("f") - mean
                    ) / scale
                    for dst, rays in zip(descriptors, (r10, r13), strict=True):
                        activation = softmax(x @ rays.T, axis=1)
                        dst[j] = np.r_[activation.mean(0), activation.max(0)]
                for name, log in tasks.items():
                    y = (truth == name).astype(int)
                    tr = train & (table.lengths > 0)
                    te = test & (table.lengths > 0)
                    if len(np.unique(y[tr])) < 2:
                        continue
                    logits = np.column_stack(
                        [probe(x, y, table.groups, tr, te) for x in descriptors]
                    )
                    loss = np.logaddexp(0, logits) - y[te, None] * logits
                    log.append(
                        np.column_stack(
                            [table.rows[te], table.groups[te], y[te], logits, loss]
                        )
                    )
            done += 1
            progress(out, UNITS[1], done, 25)
        sub = {}
        for name in names:
            if not tasks.get(name):
                sub[name] = None
                continue
            values = np.vstack(tasks[name])
            assert len(values) == len(set(values[:, 0])) and np.isfinite(values).all()
            y = values[:, 2]
            loss = values[:, -2:]
            key = f"{tag}-{name}"
            path = out / (key + ".npz")
            batchwrite(path, values=values)
            files[key] = lane.pin(path)
            sub[name] = {
                "positive": int(y.sum()),
                "omitted": len(label) - len(y),
                "auc": [float(roc_auc_score(y, v)) for v in values[:, 3:5].T],
                "loss": interval(
                    [
                        sums(
                            values[:, 1],
                            np.column_stack([loss, loss[:, 0] - loss[:, 1]]),
                        )
                    ],
                    "TP292:" + key,
                ),
            }
        results[tag] = sub
    return {"panels": results, "pins": files, "source": fits["parent"]}


def factors(x, rest, allow_rest):
    v = lift(x)
    rays = lift(unit(spa(x, 10, True)))
    origin = lift(rest[None, :]) if allow_rest else np.zeros((1, v.shape[1]))
    w = np.full((len(x), 10), 0.1)
    eps = np.full((1, 10), 0.05 if allow_rest else 0.0)
    for _ in range(20):
        step = 1 / (np.linalg.norm(rays, 2) ** 2 + 1e-9)
        if allow_rest:
            eps = np.maximum(0, eps + step * (origin - eps @ rays) @ rays.T)
        w = np.maximum(0, w + step * (v - origin - (w - eps) @ rays) @ rays.T)
        a = np.vstack([w - eps, eps])
        b = np.vstack([v - origin, origin])
        rays = np.maximum(
            0, rays + (a.T @ (b - a @ rays)) / (np.linalg.norm(a, 2) ** 2 + 1e-9)
        )
    return rays, origin - eps @ rays, eps


def orthogonal(rays, rest):
    x = lift(rest[None, :])
    d = x - (x @ np.linalg.pinv(rays)) @ rays
    assert np.linalg.norm(d) > 1e-9
    extra = unit(d)
    assert np.max(np.abs(rays @ extra.T)) < 1e-9
    return np.vstack((rays, extra))


def reconstruction(v, rays, offset):
    y = v - offset
    gram = rays @ rays.T
    target = y @ rays.T
    step = 1 / (np.linalg.norm(gram, 2) + 1e-9)
    w = np.zeros_like(target)
    for _ in range(20):
        w = np.maximum(0, w + step * (target - w @ gram))
    return np.mean((y - w @ rays) ** 2, axis=1)


def tonic(root, out, check):
    fits, _ = inputs(root)
    rng = np.random.default_rng(seed("TP292-tonic:shift"))
    raw = rng.normal(size=(640, 20))
    err = float(np.abs(centered(raw) - centered(raw + rng.normal(size=20))).max())
    assert err < 1e-12
    files = {}
    pieces = []
    for e in fits["artifacts"]:
        if e["panel"] != "seamless":
            continue
        check()
        with readfit(root, e) as f:
            train, mu, scale, held, g = (
                f["train"],
                f["mu"],
                f["scale"],
                f["held"],
                f["addresses"][:, 2],
            )
        z = (train - mu) / scale
        norm = np.linalg.norm(train, axis=1)
        order = np.argsort(norm, kind="stable")
        size = max(1, len(order) // 10)
        low = norm[order[size - 1]]
        rest = z[order[:size]].mean(0)
        high = z[order[-int(np.ceil(len(z) * 0.30)) :]]
        zero, base, _ = factors(high, rest, False)
        rays, origin, eps = factors(high, rest, True)
        extra = orthogonal(zero, rest)
        log = []
        for j in range(0, len(held), 8192):
            check()
            block = held[j : j + 8192].astype(float)
            v = lift((block - mu) / scale)
            x, y, u = (
                reconstruction(v, r, o)
                for r, o in ((zero, base), (rays, origin), (extra, base))
            )
            log.append(
                np.column_stack(
                    [
                        g[j : j + len(block)],
                        np.linalg.norm(block, axis=1) <= low,
                        x,
                        y,
                        u,
                        x - y,
                        u - y,
                    ]
                )
            )
            progress(out, UNITS[2], sum(map(len, pieces)) + j + len(block), 2070861)
        values = np.vstack(log)
        assert np.isfinite(values).all()
        path = out / f"tonic-{e['fold']}.npz"
        batchwrite(
            path,
            values=values,
            zero=zero,
            tonic=rays,
            extra=extra,
            offset=origin,
            rest=rest,
            epsilon=eps,
            threshold=low,
        )
        files[path.name] = lane.pin(path)
        pieces.append(values)
    values = np.vstack(pieces)
    assert (
        len(files) == 5
        and len(values) == 2070861
        and len(np.unique(values[:, 0])) == 32
    )
    result = {}
    for name, mask in (
        ("all", np.ones(len(values), bool)),
        ("lower", values[:, 1] == 1),
    ):
        block = values[mask]
        result[name] = interval(
            [sums(block[:, 0], block[:, 2:])], "TP292-tonic:" + name
        )
    return {
        "source": OBSERVED,
        "panels": result,
        "shift": err,
        "namedEffect": None,
        "pins": files,
        "terms": ["zero", "rest", "extra", "zero-rest", "extra-rest"],
    }


def run(root, out, name, check):
    return dict(zip(UNITS, (occupancy, category, tonic), strict=True))[name](
        root, out, check
    )
