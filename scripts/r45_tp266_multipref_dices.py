"""TP266. Cross-fitted rater disagreement on MultiPref using 38 pinned coordinates."""

import hashlib
import itertools
import json
import os
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r45_lock import seed
from r45_tp251 import save
from r45_tp258_ext_dices import fit
from r45_tp266_multipref import MANIFEST
from scipy.special import expit

HOST = "W"
NEEDS = ("TP266-multipref",)
UNIT = "TP266-multipref-dices"
PARENT = "456b6df9320eac3aa84ac07330f37051c3a7a646d96b4d60c9aa9b9e9a45c7b9"
SOURCE = "6532cdfa3e1c983d9b2541eb5c76e23d70a07acd5cb03c38306ea69c2d0eebaf"
REG = "22e90646c03230dd8c00fe1cb98ff38149adc445467fd11c8050916ca8fcfbb9"
Q21 = "574e724abfdeafbe0ce067a495f21142cc0a557f9a560a1cf796ae816f1e8695"
PARAMS = "c5167c61acbbb774dd6c2eb046d462b4c2187c7c5076c569140491eb6faf8874"


def sig(b):
    return hashlib.sha256(b).hexdigest()


def components(keys):
    parents = list(range(len(keys)))
    seen = {}

    def find(i):
        while i != parents[i]:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i

    for i, (pid, prompt, a, b) in enumerate(keys):
        for field, raw in enumerate((pid, prompt, a, b)):
            s = " ".join(raw.casefold().split())
            if s:
                j = seen.setdefault((min(2, field), sig(s.encode())), i)
                parents[find(i)] = find(j)
    return np.unique([find(i) for i in range(len(keys))], return_inverse=True)[1]


def intake(check, previous):
    base = Path(os.environ["SOUNDING_LINE_DATA_ROOT"]) / "open/multipref"
    assert lane.pin(base / "MANIFEST.json") == MANIFEST
    file = base / "raw/MultiPref-Train.jsonl"
    assert lane.pin(file) == SOURCE
    people = set()
    panels = []
    keys = []
    pre = []
    with file.open("rb") as stream:
        for i, row in enumerate(map(json.loads, stream)):
            if not i % 300:
                check()
            d = defaultdict(set)
            for name in ("normal_worker_annotations", "expert_worker_annotations"):
                votes = row[name] or []
                if isinstance(votes, str):
                    votes = json.loads(votes)
                if isinstance(votes, dict):
                    votes = votes.values()
                for v in votes:
                    r, val = v["evaluator"], v["overall_pref"]
                    if r is not None and val is not None:
                        d[r].add(str(val))
            clean = {k: next(iter(v)) for k, v in d.items() if len(v) == 1}
            if len(clean) < 2:
                continue
            pre.append(
                np.mean([x != y for x, y in itertools.combinations(clean.values(), 2)])
            )
            people.update(clean)
            a, b = row["completion_a"], row["completion_b"]
            if not a or not b or not a.strip() or not b.strip():
                continue
            keys.append((str(row["prompt_id"]), row["text"] or "", a, b))
            panels.append(clean)
    assert len(pre) == previous["items"] and len(people) == previous["raters"]
    assert abs(np.mean(pre) - previous["different"]) < 1e-12
    ranks = {
        v: i
        for i, v in enumerate(
            sorted(people, key=lambda r: seed(UNIT + ":rater:" + repr(r)))
        )
    }
    groups = components(keys)
    folds = np.array([seed(UNIT + ":component:" + str(k)) % 5 for k in groups])
    pairs = []
    counts = []
    for i, v in enumerate(panels):
        for half in (0, 1):
            raters = sorted((ranks[r], l) for r, l in v.items() if ranks[r] % 2 == half)
            if len(raters) < 2:
                continue
            counts.append((i, half))
            for (a, va), (b, vb) in itertools.combinations(raters, 2):
                pairs.append((len(counts) - 1, a, b, int(va != vb)))
    assert len(counts) > 100
    ix, half = np.array(counts).T
    bin_, left, right, obs = np.array(pairs).T
    assert (
        np.all(left != right)
        and np.all(left % 2 == right % 2)
        and np.all(half[bin_] == left % 2)
    )
    for h in range(2):
        assert len(set(left[left % 2 == h]) | set(right[right % 2 == h])) >= 11
        assert set(folds[ix[half == h]]) == set(range(5))
    targets = np.bincount(bin_, weights=obs) / np.bincount(bin_)
    lookup = {}
    menus = np.array(
        [[lookup.setdefault(t, len(lookup)) for t in keys[i][-2:]] for i in ix]
    )
    return (
        list(lookup),
        menus,
        {
            "folds": folds[ix],
            "half": half,
            "groups": groups[ix],
            "items": ix,
            "y": targets,
            "pairs": np.array(pairs),
            "raters": len(people),
            "eligibleMenus": len(keys),
        },
    )


def summarize(x):
    return np.column_stack((x.mean(1), np.abs(x[:, 0] - x[:, 1])))


def predict(plain, scores, y, folds, half, check):
    logits = np.full((len(y), 2), np.nan)
    for h in (0, 1):
        for k in range(5):
            check()
            train = (half != h) & (folds != k)
            test = (half == h) & (folds == k)
            assert train.any() and test.any()
            use = train | test
            for j, x in enumerate((plain, np.column_stack((plain, scores)))):
                logits[test, j] = fit(x[use], train[use], y[use])
    assert np.isfinite(logits).all()
    return logits


def weights(pairs, rw):
    idx, a, b, dis = pairs.T
    w = rw[a] * rw[b]
    cnt = np.bincount(idx, weights=w)
    return (cnt > 0), np.bincount(idx, weights=w * dis) / np.maximum(cnt, 1)


def intervals(logits, info, check, draws=2000):
    pairs = info["pairs"]
    _, g = np.unique(info["groups"], return_inverse=True)
    n = int(g.max()) + 1
    r = info["raters"]
    rng = np.random.default_rng(seed(UNIT + ":crossed"))
    d = np.diff(np.logaddexp(0, logits), axis=1).ravel()
    m = np.diff(logits, axis=1).ravel()
    values = []
    for i in range(draws):
        if i % 50 == 0:
            check()
        rw = np.bincount(rng.integers(0, r, r), minlength=r)
        valid, rate = weights(pairs, rw)
        gw = np.bincount(rng.integers(0, n, n), minlength=n)[g] * valid
        values.append(float(gw @ (m * rate - d) / gw.sum()))
    assert np.isfinite(values).all()
    return np.array(values)


def fixture():
    keys = [
        ("1", "one", "X", "b"),
        ("2", "two", "c", " x "),
        ("3", "TWO", "d", "f"),
        ("4", "4", "h", "g"),
    ]
    assert components(keys).tolist() == [0, 0, 0, 1]
    v = np.arange(48).reshape(8, 2, 3)
    assert np.array_equal(summarize(v), summarize(v[:, ::-1]))
    pairs = np.array([[0, 0, 1, 1], [0, 0, 2, 0], [0, 1, 2, 1], [1, 1, 2, 0]])
    mask, y = weights(pairs, np.array([2, 0, 2]))
    assert mask.tolist() == [True, False] and y[0] == 0
    i = np.arange(200)
    y = i % 2
    z = predict(
        np.zeros((200, 1)), y[:, None], y, (i // 4) % 5, (i // 2) % 2, lambda: None
    )
    assert np.allclose(z[:, 0], 0, atol=1e-6) and np.array_equal(z[:, 1] > 0, y)
    return {
        "flat": 0.5,
        "planted": len(y),
        "duplicatesExcluded": True,
        "grouping": True,
    }


def encode(root, dest, texts, check):
    import torch
    from transformers import AutoModel, AutoTokenizer

    assert not torch.cuda.is_available()
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)

    weeks = Path(".local/week-20261122")
    reg = weeks / "registration.json"
    assert lane.pin(reg) == REG
    pins = lane.read(reg)["models"]
    modeldir = weeks / "TP58-candidate-b/payload/models"
    for name in ("base", "worry"):
        for file in ("config.json", "tokenizer.json", "model.safetensors"):
            key = name + "/" + file
            assert lane.pin(modeldir / key) == pins[key]
            if name == "base":
                assert pins[key] == pins["need/" + file]
    for filename in ("tags.npz", "channels.npz", "worry.npz"):
        assert lane.pin(modeldir / filename) == pins[filename]
    q = weeks / "verified-Q21-574e724abfde"
    assert lane.pin(q / "receipt.json") == Q21
    assert (
        lane.pin(q / "pride.npz")
        == lane.read(q / "receipt.json")["outputs"]["pride.npz"]
    )
    receipt = lane.read(root / "tp266-param-return.json")
    assert (
        receipt["source"] == PARAMS and receipt["bytes"] == 28096 and receipt["noRows"]
    )
    heads = []
    for key, pin in zip(
        ("center.npy", "coef.npy", "offset.npy"),
        (
            "4bf252415ceeca33d42956823bf213605c287d45217f446b83da378aa4318312",
            "6126fb7885aeb9f97feae57de1ed6a4b81308d5f146a5bd4a2c97b643f8fce66",
            "93100caa37cac461f158f57aa7472094f77458898571aaf4bb7b623d686e2498",
        ),
        strict=True,
    ):
        arr = root / "tp266-appraisal" / key
        assert lane.pin(arr) == pin == receipt["files"][key][1]
        heads.append(np.load(arr, allow_pickle=False))
    center, coef, offset = heads
    with np.load(q / "pride.npz", allow_pickle=False) as a:
        pride = a["theta"].ravel()
    with np.load(modeldir / "channels.npz", allow_pickle=False) as a:
        constants, active, params = a["constants"], a["active"], a["parameters"]
    order = sig(b"".join(hashlib.sha256(t.encode()).digest() for t in texts))
    signature = sig(
        (lane.pin(Path(__file__)) + SOURCE + REG + Q21 + order + PARAMS).encode()
    )
    pins_used = []
    results = []
    checks = []
    seconds = 0.0
    for layer, name in enumerate(("base", "worry")):
        check()
        folder = modeldir / name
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
        with np.load(
            modeldir / ("tags.npz" if name == "base" else "worry.npz"),
            allow_pickle=False,
        ) as a:
            weight, bias = a["weights"], a["bias"]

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
            assert np.allclose(np.linalg.norm(x, axis=1), 1.0, atol=1e-5)
            pred = (x @ weight.T + bias).reshape(len(batch), -1)
            if name == "worry":
                return pred
            chan = np.tile(constants, (len(batch), 1))
            chan[:, active] = expit(x.astype(float) @ params[:-1] + params[-1])
            return np.column_stack(
                (
                    chan,
                    expit(x @ pride[:-1] + pride[-1]),
                    expit(pred),
                    (x.astype(float) - center) @ coef + offset,
                )
            )

        probe = ["A short reply.", "Here is a different reply, slightly longer."]
        error = float(np.max(np.abs(score(probe)[0] - score(probe[:1])[0])))
        assert error < 1e-4
        checks.append(error)
        pieces = []
        for i in range(0, len(texts), 32):
            check()
            path = dest / f"{name}-{i:06}.npz"
            if not path.exists():
                t = time.perf_counter()
                batch = score(texts[i : i + 32])
                save(
                    path,
                    values=batch,
                    index=i,
                    signature=signature,
                    kind=name,
                    seconds=time.perf_counter() - t,
                )
            with np.load(path, allow_pickle=False) as a:
                assert (
                    a["signature"].item() == signature
                    and int(a["index"]) == i
                    and a["kind"].item() == name
                )
                values = a["values"]
                assert values.shape == (min(32, len(texts) - i), 1 if layer else 37)
                assert np.isfinite(values).all()
                pieces.append(values)
                seconds += float(a["seconds"])
            pins_used.append(lane.pin(path))
            lane.write(
                dest / "progress.json",
                {
                    "finished": layer * len(texts) + i + len(values),
                    "total": 2 * len(texts),
                    "stage": name,
                    "seconds": seconds,
                    "batches": len(pins_used),
                },
            )
        results.append(np.vstack(pieces))
        del score, model, tokenizer
    codes = np.column_stack((results[0][:, :29], results[1], results[0][:, 29:]))
    assert (
        codes.shape == (len(texts), 38)
        and np.all(codes.std(0) > 1e-8)
        and np.unique(codes, axis=1).shape[1] == 38
    )
    return codes, {
        "signature": signature,
        "source": SOURCE,
        "models": REG,
        "parameters": PARAMS,
        "checks": checks,
        "seconds": seconds,
        "replies": len(texts),
        "batches": sig("".join(pins_used).encode()),
        "width": 38,
    }


def run(w, root, check):
    controls = fixture()
    rec = root / "results/TP266-multipref.json"
    assert lane.pin(rec) == PARENT
    previous = lane.read(rec)["result"]["metrics"]["all"]
    texts, menus, panel = intake(check, previous)
    dest = root / UNIT
    dest.mkdir(exist_ok=True)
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
    scores, audit = encode(root, dest, texts, check)
    simple = summarize(plain[menus])
    full = summarize(scores[menus])
    y = panel["y"]
    logits = predict(simple, full, y, panel["folds"], panel["half"], check)
    loss = np.logaddexp(0, logits) - y[:, None] * logits
    draws = intervals(logits, panel, check)
    out = dest / "held.npz"
    save(out, logits=logits, draws=draws, **panel)
    return {
        "eligible": True,
        "controls": controls,
        "audit": audit,
        "heldPin": lane.pin(out),
        "observations": len(y),
        "menus": len(set(panel["items"])),
        "sourceMenus": previous["items"],
        "groups": len(set(panel["groups"])),
        "participants": len(set(panel["pairs"][:, 1:3].ravel())),
        "pairs": len(panel["pairs"]),
        "different": float(y.mean()),
        "simple": float(loss[:, 0].mean()),
        "augmented": float(loss[:, 1].mean()),
        "gain": float((loss[:, 0] - loss[:, 1]).mean()),
        "draws": len(draws),
        "bounds": np.quantile(draws, [0.025, 0.975]).tolist(),
    }
