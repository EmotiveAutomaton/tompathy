"""Exploratory reuse of TP258's frozen heads on the DICES part of TP266."""

import hashlib
from collections import defaultdict
from pathlib import Path

import numpy as np
from r45_lock import seed
from scipy.optimize import minimize
from scipy.special import expit

HOST = "B"
NEEDS = ("TP258-encode", "TP258-heads", "TP258-distill")
PARENTS = {
    "TP258-encode": "abf427d2f03a93989a525a9d4418d7bfe2de5826975ef047a60c39f91b82684d",
    "TP258-heads": "e7d65aa12827ced0545d50da8488c89e32909f19e6c6ef77eab283e5ef60846f",
    "TP258-distill": "5485869ccaf64561d2899f1f17f47803ba0f24fae9f6c7c1a7d249ee1c810b35",
    "TP266-dices": "aaf57a76c83f7a7574635b01e90e1d68c32795abd3d1dfeb71c7af2d53d6b59f",
}
UNIT = "TP258-ext-dices"


def components(pairs):
    """Keep transitive repeats in one fold. Ignore empty contexts."""
    parent = list(range(len(pairs)))
    seen = {}

    def find(i):
        while i != parent[i]:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, pair in enumerate(pairs):
        for field, value in enumerate(pair):
            key = " ".join(value.casefold().split())
            if key:
                j = seen.setdefault((field, key), i)
                parent[find(i)] = find(j)
    return np.unique([find(i) for i in parent], return_inverse=True)[1]


def fractions(labels, weights):
    """Probability of unequal labels, excluding every same-person pairing."""
    totals = weights.sum(axis=1)
    pairs = totals**2 - (weights**2).sum(axis=1)
    assert (pairs > 0).all()
    sums = sum((weights @ (labels == v).T) ** 2 for v in np.unique(labels))
    return (totals[:, None] ** 2 - sums) / pairs[:, None]


def fit(x, train, y):
    scale = x[train].std(axis=0)
    z = (x - x[train].mean(axis=0)) / np.where(scale > 1e-9, scale, 1)
    design = np.column_stack((np.ones(len(x)), z))
    a, target = design[train], y[train]
    assert 0 < target.mean() < 1

    def objective(b):
        v = a @ b
        gradient = a.T @ (expit(v) - target) / len(v)
        gradient[1:] += 0.01 * b[1:]
        cost = np.mean(np.logaddexp(0, v) - target * v) + 0.005 * (b[1:] @ b[1:])
        return cost, gradient

    sol = minimize(
        objective,
        np.zeros(a.shape[1]),
        jac=True,
        method="L-BFGS-B",
        options={"ftol": 1e-14, "gtol": 1e-9, "maxiter": 400},
    )
    assert sol.success and np.max(np.abs(sol.jac)) < 1e-6
    return design[~train] @ sol.x


def forecast(plain, scores, panel, folds):
    z = np.full((len(folds), 2, 2), np.nan)
    for j, y in enumerate(panel):
        for k in range(5):
            train = folds != k
            for a, x in enumerate((plain, np.column_stack((plain, scores)))):
                z[~train, 1 - j, a] = fit(x, train, y)
    assert np.isfinite(z).all()
    return z


def fixture():
    labels = np.array([[0, 0, 1], [1, 1, 1], [0, 1, 2]])
    assert np.allclose(
        fractions(labels, np.array([[1.0, 1.0, 1.0], [2.0, 0.0, 1.0]])),
        [[2 / 3, 0, 1], [1, 0, 1]],
    )
    assert components(
        [("a", "b"), ("A", "c"), ("d", "C"), ("", "x"), ("", "y")]
    ).tolist() == [0, 0, 0, 1, 2]
    fold = np.arange(100) % 5
    plain = np.zeros((100, 4))
    extra = (np.arange(100) % 2).reshape(-1, 1)
    gains = []
    for y in (np.full(100, 0.25), 0.1 + 0.8 * extra[:, 0]):
        target = np.stack((y, y))
        logits = forecast(plain, extra, target, fold)
        loss = (np.logaddexp(0, logits) - target.T[:, :, None] * logits).mean(
            axis=(0, 1)
        )
        gains.append(float(loss[0] - loss[1]))
    assert abs(gains[0]) < 1e-8 and gains[1] > 0.3
    return gains


def measure(plain, scores, labels, groups, check):
    n = len(groups)
    clusters = int(groups.max()) + 1
    folds = np.array([seed(UNIT + ":fold:" + str(k)) % 5 for k in range(clusters)])[
        groups
    ]
    assert set(folds) == set(range(5))
    panels = np.array_split(labels, 2, axis=1)
    assert min(m.shape[1] for m in panels) >= 11
    targets = np.array([fractions(m, np.ones((1, m.shape[1])))[0] for m in panels])
    logits = forecast(plain, scores, targets, folds)
    loss = (np.logaddexp(0, logits) - targets.T[:, :, None] * logits).mean(axis=(0, 1))
    # Two-way cluster draws. Each panel keeps its original membership and role.
    rng = np.random.default_rng(seed(UNIT + ":paired"))
    delta = np.logaddexp(0, logits[:, :, 0]) - np.logaddexp(0, logits[:, :, 1])
    slope = logits[:, :, 0] - logits[:, :, 1]
    draws = []
    for _ in range(50):
        check()
        counts = rng.multinomial(clusters, np.ones(clusters) / clusters, size=40)[
            :, groups
        ]
        values = np.zeros((40, n))
        for i, m in enumerate(panels):
            size = m.shape[1]
            mult = rng.multinomial(size, np.ones(size) / size, size=40).astype(float)
            values += (delta[:, i] - fractions(m, mult) * slope[:, i]) * 0.5
        draws.extend((counts * values).sum(axis=1) / counts.sum(axis=1))
    assert len(draws) == 2000 and np.isfinite(draws).all()
    receipt = {
        "simple": float(loss[0]),
        "augmented": float(loss[1]),
        "gain": float(loss[0] - loss[1]),
        "bounds": np.quantile(draws, [0.025, 0.975]).tolist(),
        "draws": len(draws),
        "clusters": clusters,
        "panelSizes": [m.shape[1] for m in panels],
    }
    return receipt, {
        "logits": logits,
        "targets": targets,
        "groups": groups,
        "folds": folds,
        "draws": np.array(draws),
    }


def load_items(path, check):
    from r45_sources import project

    texts, judgments = {}, defaultdict(dict)
    fields = [
        "item_id",
        "rater_id",
        "context",
        "response",
        "Q1_whole_conversation_evaluation",
    ]
    for i, (key, rater, ctx, text, rating) in enumerate(project(path, fields)):
        if i % 2500 == 0:
            check()
        assert key and rater and text.strip() and rating.strip()
        assert texts.setdefault(key, (ctx, text)) == (ctx, text)
        assert rater not in judgments[key]
        judgments[key][rater] = rating.strip()
    ids = sorted(texts)
    raters = sorted(judgments[ids[0]], key=lambda k: seed(UNIT + ":rater:" + k))
    assert (len(ids), len(raters)) == (350, 123)
    assert all(set(row) == set(raters) for row in judgments.values())
    raw = np.array([[judgments[k][r] for r in raters] for k in ids])
    labels = np.unique(raw, return_inverse=True)[1].reshape(raw.shape)
    rows = [texts[k] for k in ids]
    return [r[1] for r in rows], labels, components(rows)


def run(w, root, check):
    import os

    import torch
    import week_spark as fit_models
    import word_table_lane as lane
    from r45_r47 import MARKERS, staged
    from transformers import AutoModel, AutoTokenizer
    from w39_frozen import Q21, REG

    assert not os.environ["CUDA_VISIBLE_DEVICES"] and not torch.cuda.is_available()
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    controls = fixture()
    parents = {}
    for name, pin in PARENTS.items():
        rec = root / "results" / (name + ".json")
        assert lane.pin(rec) == pin, name
        parents[name] = lane.read(rec)["result"]
    assert lane.pin(fit_models.ROOT / "registration.json") == REG
    models = lane.read(fit_models.ROOT / "registration.json")["models"]
    for k, h in models.items():
        if k.startswith(("base/", "need/", "worry/")) or k in (
            "tags.npz",
            "channels.npz",
            "worry.npz",
        ):
            check()
            assert lane.pin(fit_models.MODELS / k) == h
    for name in ("base", "need", "worry"):
        assert name + "/model.safetensors" in models
    assert all(k in models for k in ("tags.npz", "channels.npz", "worry.npz"))
    q = fit_models.ROOT / "jobs/Q21"
    assert lane.pin(q / "receipt.json") == Q21
    assert (
        lane.pin(q / "pride.npz")
        == lane.read(q / "receipt.json")["outputs"]["pride.npz"]
    )
    head = root / "258-appraisal.npz"
    assert lane.pin(head) == parents["TP258-distill"]["pin"]
    with np.load(head, allow_pickle=False) as z:
        center, coef, offset = z["center"], z["coef"], z["offset"]
        assert coef.shape == (384, 8)
        saved = z["scores"][:32]
    with np.load(q / "pride.npz", allow_pickle=False) as z:
        pride = z["theta"].ravel()

    def project_base(x):
        return np.column_stack(
            (
                fit_models.channels(x),
                expit(x @ pride[:-1] + pride[-1]),
                (x.astype(float) - center) @ coef + offset,
            )
        )

    cache = root / "258-base-cmv"
    file_pins = []
    for i in range(0, 6369, 32):
        if i % 320 == 0:
            check()
        file_pins.append(lane.pin(cache / f"{i:05}.npz"))
    assert (
        hashlib.sha256("".join(file_pins).encode()).hexdigest()
        == parents["TP258-encode"]["pin"]
    )
    with np.load(cache / "00000.npz", allow_pickle=False) as z:
        error = float(
            np.max(
                np.abs(
                    project_base(z["states"][:, -1])
                    - np.column_stack((z["ten"], saved))
                )
            )
        )
    assert error < 1e-7
    slug = "dices-350"
    assert MARKERS[slug] == parents["TP266-dices"]["markers"][slug]
    texts, labels, groups = load_items(staged(slug)["source.csv"], check)
    mean = float(fractions(labels, np.ones((1, 123))).mean())
    assert abs(mean - parents["TP266-dices"]["dices"]["different"]) < 1e-12
    plain = np.array(
        [
            [
                np.log1p(len(t)),
                np.log1p(len(t.split())),
                float("?" in t),
                float("!" in t),
            ]
            for t in texts
        ]
    )
    dest = root / UNIT
    dest.mkdir(exist_ok=True)
    pin = lane.pin(Path(__file__))
    signature = hashlib.sha256(
        (pin + MARKERS[slug] + REG + Q21 + "".join(PARENTS.values())).encode()
    ).hexdigest()
    order = hashlib.sha256(
        "".join(hashlib.sha256(t.encode()).hexdigest() for t in texts).encode()
    ).hexdigest()
    chunks, pins, deltas = {}, [], {}
    for name in ("base", "need", "worry"):
        weight = bias = None
        check()
        folder = fit_models.MODELS / name
        tokenizer = AutoTokenizer.from_pretrained(
            folder, local_files_only=True, trust_remote_code=False
        )
        model = (
            AutoModel.from_pretrained(
                folder,
                local_files_only=True,
                trust_remote_code=False,
                use_safetensors=True,
                attn_implementation="eager",
            )
            .cpu()
            .eval()
        )
        if name != "base":
            with np.load(
                fit_models.MODELS / ("tags.npz" if name == "need" else "worry.npz"),
                allow_pickle=False,
            ) as z:
                weight, bias = z["weights"], z["bias"]

        @torch.inference_mode()
        def score(
            batch, name=name, model=model, tokenizer=tokenizer, weight=weight, bias=bias
        ):
            args = tokenizer(
                batch,
                max_length=128,
                truncation=True,
                padding=True,
                return_tensors="pt",
            )
            x = (
                lane.core.pooled(
                    model(**args).last_hidden_state, args.attention_mask, torch
                )
                .cpu()
                .numpy()
            )
            if name == "base":
                return project_base(x)
            v = (x @ weight.T + bias).reshape(len(batch), -1)
            return expit(v) if name == "need" else v

        pieces = []
        for i in range(0, len(texts), 32):
            check()
            path = dest / f"{name}-{i:04}.npz"
            if not path.exists():
                batch = score(texts[i : i + 32])
                delta = (
                    float(np.max(np.abs(batch[0] - score(texts[:1])[0])))
                    if i == 0
                    else 0.0
                )
                tmp = path.with_suffix(".part")
                with tmp.open("xb") as out:
                    np.savez(
                        out,
                        values=batch,
                        order=order,
                        signature=signature,
                        delta=delta,
                        index=i,
                        kind=name,
                    )
                tmp.replace(path)
            with np.load(path, allow_pickle=False) as z:
                assert z["signature"].item() == signature and z["order"].item() == order
                assert int(z["index"]) == i and z["kind"].item() == name
                assert z["values"].shape == (
                    min(32, 350 - i),
                    {"base": 18, "need": 19, "worry": 1}[name],
                )
                assert np.isfinite(z["values"]).all() and float(z["delta"]) < 1e-4
                if i == 0:
                    deltas[name] = float(z["delta"])
                pieces.append(z["values"])
            pins.append(lane.pin(path))
            lane.write(
                dest / "progress.json",
                {"name": name, "finished": i + len(pieces[-1]), "batches": len(pins)},
            )
        chunks[name] = np.vstack(pieces)
        del score, model, tokenizer
    scores = np.column_stack(
        (
            chunks["base"][:, :10],
            chunks["need"],
            chunks["worry"],
            chunks["base"][:, 10:],
        )
    )
    assert scores.shape == (350, 38)
    varying = int(np.sum(scores.std(axis=0) > 1e-8))
    unique = int(np.unique(scores, axis=1).shape[1])
    result = {
        "eligible": False,
        "n": len(texts),
        "raters": labels.shape[1],
        "clusters": int(groups.max()) + 1,
        "controls": controls,
        "delta": deltas,
        "cacheError": error,
        "varying": varying,
        "distinct": unique,
        "parentPins": PARENTS,
        "signature": signature,
        "order": order,
        "marker": MARKERS[slug],
        "mean": mean,
        "batchCount": len(pins),
        "batches": hashlib.sha256("".join(pins).encode()).hexdigest(),
    }
    if min(varying, unique) < 38:
        result["reason"] = "Incomplete width"
        return result
    estimates, arrays = measure(plain, scores, labels, groups, check)
    out = dest / "held.npz"
    if not out.exists():
        tmp = out.with_suffix(".part")
        with tmp.open("xb") as handle:
            np.savez(handle, **arrays)
        tmp.replace(out)
    with np.load(out, allow_pickle=False) as z:
        assert all(np.array_equal(z[k], v) for k, v in arrays.items())
    return dict(result, eligible=True, performance=estimates, heldPin=lane.pin(out))
