"""Sealed clocks, fixed donor maps, held partner forecasts and text transfer."""

import os

import numpy as np
import word_table_lane as lane
from r46_features import batchwrite, pins
from r49_student import fit, predict
from r50_diagnostics import signed
from r50_dual_input import transcript
from r50_live import predict as ridge
from r50_lock import seed
from r50_speech import receipt
from scipy.special import expit, rel_entr

UNITS = ["TP293-dual", "TP293-distill"]
SOURCE = "4c8deb69e9a09370704f26f1aca56aca8b9cb8b47725c630387f70d46100ec16"
MAPS = "68c0e176bc3b33be6133faa2402acc268ede0559e94ff77d0b22640c3f4817b7"
SIZES = (10, 13)


def report(out, name, step, done, total):
    lane.write(
        out / "progress.json",
        {"unit": name, "step": step, "done": done, "total": total},
    )


def authenticated(root):
    prep = signed(root, 14, UNITS[0], SOURCE)
    fits = signed(root, 15, UNITS[0], MAPS)
    assert (
        fits["source"] == SOURCE
        and fits["qualified"]
        and fits["routes"] == "continuous"
    )
    assert len(fits["projections"]) == 5 and all(t["passed"] for t in fits["folds"])
    assert all(max(v) < 0.15 for row in fits["folds"] for v in row["held"].values())
    first = root / "jan01a-w14"
    assert (
        lane.pin(first / "aligned.npz") == prep["manifest"]
        and lane.pin(first / "donors.npz") == prep["donors"]
    )
    with np.load(first / "aligned.npz", allow_pickle=False) as z:
        table = {k: z[k] for k in z.files}
    n = 0
    features = []
    for h in prep["text"]:
        path = first / f"text-{n:05}.npz"
        assert lane.pin(path) == h
        with np.load(path, allow_pickle=False) as z:
            v = z["x"]
            assert np.array_equal(z["keys"], table["keys"][n : n + len(v)])
            features.append(v)
            n += len(v)
    table["embedding"] = np.vstack(features).astype(float)
    assert table["embedding"].shape == (12444, 384) and len(table["eligible"]) == 4982
    for fold, h in enumerate(fits["projections"]):
        assert lane.pin(root / f"jan01a-w15/teacher-{fold}.npz") == h
    return prep, table


def match(root, table, full):
    select = np.arange(12444) if full else table["eligible"]
    g = table["groups"][select]
    f = table["folds"][select]
    with np.load(root / "jan01a-w14/donors.npz", allow_pickle=False) as z:
        donor = z["complete" if full else "prefix"]
    assert donor.shape == (200, len(g)) and donor.min() >= 0 and donor.max() < len(g)
    assert np.all(g[donor] != g) and np.all(f[donor] == f)
    assert len(set(zip(g, f, strict=True))) == len(np.unique(g)) == (27 if full else 26)
    return g, f, donor


def roles(f, j):
    test = f == j
    train = ~(test | (f == (j + 1) % 5))
    assert train.any() and test.any() and not (train & test).any()
    return train, test


def intervals(g, gain, key):
    """Component draws, keeping every observation within that component."""
    assert len(gain) == len(g) and np.isfinite(gain).all()
    _, idx, n = np.unique(g, return_inverse=True, return_counts=True)
    a = np.zeros((len(n), gain.shape[1]))
    np.add.at(a, idx, gain)
    rng = np.random.default_rng(seed(key))
    w = rng.multinomial(len(n), np.full(len(n), 1 / len(n)), size=2000)

    def summarize(z, m):
        observed = z.sum(0) / m.sum()
        draws = (w @ z) / (w @ m)[:, None]
        return {
            "mean": observed.tolist(),
            "ci": np.quantile(draws, [0.025, 0.975], axis=0).tolist(),
            "p": ((1 + np.sum(draws - observed >= observed, axis=0)) / 2001).tolist(),
        }

    return {
        "primary": summarize(a, n),
        "sensitivity": summarize(a / n[:, None], np.ones(len(n))),
        "components": len(n),
        "n": len(g),
    }


def logits(x, y, tr, te):
    a = (x - x[tr].mean(0)) / x[tr].std(0).clip(1e-7)
    return 4 * ridge(np.c_[np.ones(len(x)), a], y - 0.5, tr)[te]


def dual(root, out, check):
    prep, table = authenticated(root)
    g, f, dd = match(root, table, False)
    ix = table["eligible"]
    words = np.column_stack([table[k] for k in ("embedding", "x", "meter")])[ix]
    link = root.parents[1] / "r49/dec30a/strangers/matched.npz"
    assert lane.pin(link) == prep["matched"]
    with np.load(link, allow_pickle=False) as saved:
        assert np.array_equal(saved["keys"], table["keys"])
        truth = saved["y"][ix].astype(float)
    assert set(np.unique(truth)) == {0, 1}
    donor = dd[0]
    predicted = np.full((len(ix), 2, 4), np.nan)
    for j in range(5):
        check()
        train, test = roles(f, j)
        base = logits(words, truth, train, test)
        with np.load(root / f"jan01a-w15/teacher-{j}.npz", allow_pickle=False) as z:
            for i, k in enumerate(SIZES):
                v = z[f"prefix{k}"]
                assert v.shape == (len(ix), 2 * k + 1)
                others = [
                    logits(x, truth, train, test)
                    for x in (v, np.c_[words, v[donor]], np.c_[words, v])
                ]
                predicted[test, i] = np.column_stack([base, *others])
        report(out, UNITS[0], "partner folds", j + 1, 5)
    assert np.isfinite(predicted).all() and np.array_equal(
        predicted[:, 0, 0], predicted[:, 1, 0]
    )
    losses = np.logaddexp(0, predicted) - truth[:, None, None] * predicted
    path = out / "timing.npz"
    batchwrite(
        path,
        y=truth,
        group=g,
        fold=f,
        donor=donor,
        logits=predicted,
        losses=losses,
        ix=ix,
    )
    comparisons = {}
    for i, k in enumerate(SIZES):
        gains = losses[:, i, :3] - losses[:, i, 3:]
        comparisons[str(k)] = intervals(g, gains, f"TP293-dual:paired:{k}")
    primary = [a["primary"] for a in comparisons.values()]
    return {
        "inputs": SOURCE,
        "maps": MAPS,
        "outcome": prep["matched"],
        "archive": lane.pin(path),
        "arms": ["words", "voice", "yoked", "dual"],
        "events": int(truth.sum()),
        "loss": losses.mean(0).tolist(),
        "estimates": comparisons,
        "minLower": min(a["ci"][0][i] for a in primary for i in (0, 2)),
        "minimum": min(a["mean"][i] for a in primary for i in (0, 2)),
        "maxP": max(a["p"][i] for a in primary for i in (0, 2)),
        "live": False,
    }


def reader(root, out, table, check):
    """Glass38 uses saved base and need vectors. Only worry has different encoder weights."""
    import torch
    from transformers import AutoModel, AutoTokenizer

    assert os.environ["CUDA_VISIBLE_DEVICES"] == "-1" and not torch.cuda.is_available()
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    folder, encoders, files, channels = pins(
        root.parents[1] / "week-20261129", root, "W", check
    )
    assert all(
        v == files.get(k.replace("base/", "need/", 1))
        for k, v in files.items()
        if k.startswith("base/")
    )
    assert files["base/model.safetensors"] != files["worry/model.safetensors"]
    old = root.parents[1] / "r49/dec30a"
    inventory = old / "wave125/seamless/index.json"
    assert (
        lane.pin(inventory)
        == receipt(old, "TP287-extract")["panels"]["seamless"]["index"]
    )
    texts = transcript(old, table, lane.read(inventory), check)
    base = table["embedding"]
    primary = channels(base)
    with np.load(folder / "tags.npz", allow_pickle=False) as z:
        needs = expit(base @ z["weights"].T + z["bias"])
    with np.load(folder / "worry.npz", allow_pickle=False) as z:
        w, b = z["weights"], z["bias"]
    checkpoint = encoders["worry"]
    tokenizer = AutoTokenizer.from_pretrained(
        checkpoint, local_files_only=True, trust_remote_code=False
    )
    model = (
        AutoModel.from_pretrained(
            checkpoint,
            local_files_only=True,
            trust_remote_code=False,
            use_safetensors=True,
            attn_implementation="eager",
        )
        .cpu()
        .eval()
    )
    parts = []
    values = []
    width = 256
    with torch.inference_mode():
        for start in range(0, len(texts), width):
            rows = []
            for pos in range(start, min(start + width, len(texts)), 32):
                check()
                batch = tokenizer(
                    texts[pos : pos + 32],
                    max_length=512,
                    truncation=True,
                    padding=True,
                    return_tensors="pt",
                )
                x = (
                    lane.core.pooled(
                        model(**batch).last_hidden_state, batch.attention_mask, torch
                    )
                    .cpu()
                    .numpy()
                )
                assert x.shape[1] == 384 and np.allclose(
                    np.linalg.norm(x, axis=1), 1, atol=2e-5
                )
                rows.append((x @ w.T + b).reshape(len(x), 1))
            path = out / f"scalar-{start:05}.npz"
            v = np.vstack(rows)
            batchwrite(path, scalar=v)
            parts.append(lane.pin(path))
            values.append(v)
            report(out, UNITS[1], "distinct worry scalar", start + len(v), len(texts))
    glass = np.column_stack(
        [primary[:, :10], needs, np.vstack(values), primary[:, 10:]]
    )
    assert glass.shape == (12444, 38) and np.isfinite(glass).all()
    path = out / "glass.npz"
    batchwrite(path, x=glass)
    return glass, {
        "signed": lane.pin(path),
        "parts": parts,
        "worry": files["worry/model.safetensors"],
    }


def metrics(target, forecast):
    assert np.all(target > 0) and np.all(forecast > 0)
    denom = np.linalg.norm(target, axis=1) * np.linalg.norm(forecast, axis=1)
    return np.column_stack(
        [rel_entr(target, forecast).sum(1), (target * forecast).sum(1) / denom]
    )


def exchange(target, forecast, other):
    own = metrics(target, forecast)
    raw = metrics(target, forecast[other]) + metrics(target[other], forecast)
    return (raw - own - own[other]) * np.array([0.5, -0.5])


def savefit(out, j, k, tag, x, target, group, train, test, check):
    # Softmax KL is used even for continuous assignments. No category decision.
    model = fit(x[train], target[train, :k], group[train], "discrete", check)
    base, head = predict(model, x[test], "discrete")
    rate = fit(x[train], target[train, k:], group[train], "continuous", check)
    fixed, estimate = predict(rate, x[test], "continuous")
    path = out / f"student-{j}-{k}-{tag}.npz"
    batchwrite(
        path,
        **model,
        **{"rate_" + n: v for n, v in rate.items()},
        index=np.flatnonzero(test),
        soft=head,
        phase=estimate.clip(0, 1),
        target=target[test],
    )
    return lane.pin(path), base, head, fixed[:, 0], estimate[:, 0].clip(0, 1)


def transfer(root, out, check):
    _, table = authenticated(root)
    group, fold, dd = match(root, table, True)
    glass, reader_proof = reader(root, out, table, check)
    text = table["embedding"]
    projections = []
    panels = {}
    n = len(group)
    for k in SIZES:
        truth = np.full((n, k + 1), np.nan)
        pred = np.full((n, 3, k), np.nan)
        phase = np.full((n, 3), np.nan)
        for j in range(5):
            check()
            tr, te = roles(fold, j)
            with np.load(root / f"jan01a-w15/teacher-{j}.npz", allow_pickle=False) as z:
                target = z[f"target{k}"]
            truth[te] = target[te]
            for i, (tag, x) in enumerate((("glass", glass), ("text", text)), start=1):
                pin, base, head, fixed, rate = savefit(
                    out, j, k, tag, x, target, group, tr, te, check
                )
                projections.append(pin)
                if i == 2:
                    assert np.allclose(pred[te, 0], base) and np.allclose(
                        phase[te, 0], fixed
                    )
                pred[te, 0], pred[te, i] = base, head
                phase[te, 0], phase[te, i] = fixed, rate
            report(out, UNITS[1], f"transfer-{k}", j + 1, 5)
        actual = truth[:, :k]
        assert (
            np.isfinite(truth).all()
            and np.isfinite(pred).all()
            and np.isfinite(phase).all()
        )
        loss = np.stack(
            [metrics(actual, arm) for arm in pred.transpose(1, 0, 2)], axis=1
        )
        mse = (phase - truth[:, k:]) ** 2
        contrasts = np.column_stack(
            [
                loss[:, 0, 0] - loss[:, 2, 0],
                loss[:, 1, 0] - loss[:, 2, 0],
                loss[:, 2, 1] - loss[:, 1, 1],
                mse[:, 0] - mse[:, 2],
                mse[:, 1] - mse[:, 2],
            ]
        )
        estimates = intervals(group, contrasts, f"TP293-distill:{k}:head")
        yokes = []
        gain = np.zeros((n, 2))
        for j, other in enumerate(dd):
            if j % 10 == 0:
                check()
            diff = exchange(actual, pred[:, 2], other)
            gain += diff / len(dd)
            yokes.append(diff.mean(0))
        gains = np.array(yokes)
        assert np.allclose(gains.mean(0), gain.mean(0))
        rates = (1 + (gains <= 0).sum(0)) / (1 + len(dd))
        paired = intervals(group, gain, f"TP293-distill:{k}:paired")
        dest = out / f"fidelity-{k}.npz"
        batchwrite(
            dest,
            truth=truth,
            soft=pred,
            phase=phase,
            loss=loss,
            rateLoss=mse,
            gains=gain,
            yokes=gains,
            groups=group,
            folds=fold,
        )
        panels[str(k)] = {
            "archive": lane.pin(dest),
            "estimates": estimates,
            "paired": paired,
            "yokeP": rates.tolist(),
            "meanLoss": loss.mean(0).tolist(),
            "switchMSE": mse.mean(0).tolist(),
        }
    lo = min(min(v["paired"]["primary"]["ci"][0]) for v in panels.values())
    p = max(max(v["paired"]["primary"]["p"] + v["yokeP"]) for v in panels.values())
    return {
        "inputs": SOURCE,
        "maps": MAPS,
        "reader": reader_proof,
        "projections": projections,
        "panels": panels,
        "arms": ["constant", "Glass38", "text"],
        "fidelity": ["KL", "cosine"],
        "minLower": lo,
        "maxP": p,
        "contrasts": [
            "KL constant-text",
            "KL Glass-text",
            "cosine text-Glass",
            "phase MSE constant-text",
            "phase MSE Glass-text",
        ],
        "yokes": 200,
        "minSupport": 0.005,
        "exported": False,
    }


def selfcheck():
    x = np.array([[0.1, 0.9], [0.75, 0.25], [0.6, 0.4]])
    d = np.array([2, 0, 1])
    assert (exchange(x, x, d) > 0).all()
    assert np.allclose(exchange(x, np.repeat(x[:1], 3, axis=0), d), 0)
    assert np.allclose(exchange(x, x, d), exchange(x[d], x[d], np.argsort(d)))
    g = np.array([0, 0, 1])
    p = intervals(g, np.array([[1.0], [1.0], [-1.0]]), "TP293:means")
    assert p["primary"]["mean"] == [1 / 3] and p["sensitivity"]["mean"] == [0.0]
    tr = np.array([1, 1, 0], bool)
    assert np.array_equal(
        logits(x, np.array([1, 0, 0]), tr, ~tr), logits(x, np.array([1, 0, 1]), tr, ~tr)
    )


def run(root, out, name, check):
    selfcheck()
    return {UNITS[0]: dual, UNITS[1]: transfer}[name](root, out, check)
