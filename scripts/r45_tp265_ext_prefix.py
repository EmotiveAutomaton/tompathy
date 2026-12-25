"""Local SOTOPIA prefix experiment, with unseen environments as folds."""

import json
import re
import time
from collections import defaultdict

import numpy as np
import word_table_lane as lane
from r45_archive25 import CHECKSUMS, SOT, projection
from r45_lock import seed
from r45_tp251 import save
from r45_tp258_ext_wiki38 import REG, digest

UNIT = "TP265-ext-prefix"
NEEDS = ("TP265-ext-rolebind",)
HOST = "W"


def prefix(actions, side, goal):
    steps = sorted({a[0] for a in actions})[:2]
    used = [a for a in actions if a[0] in steps and a[2] == side]
    kinds = ("speech", "idle", "exit", "marked_action")
    assert all(a[3] in kinds for a in used)
    # Counts describe a joint prefix. No inferred time within a step.
    reply = " ".join(
        a[4].strip()
        for a in used
        if a[3] in ("speech", "marked_action") and a[4].strip()
    )

    def words(s):
        return re.findall(r"\w+", s.casefold())

    g, t = words(goal), words(reply)
    overlap = len(set(g) & set(t))
    counts = [sum(a[3] == k for a in used) for k in kinds]
    return reply, [
        np.log1p(len(g)),
        np.log1p(len(t)),
        overlap / max(1, len(set(g))),
        overlap / max(1, len(set(g) | set(t))),
        *counts,
        float(side == "B"),
    ]


def predict(x, y, groups, check):
    pred = np.zeros(len(y))
    err = 0.0
    for i in np.unique(groups):
        check()
        tr = groups != i
        _, ix, n = np.unique(groups[tr], return_inverse=True, return_counts=True)
        w = 1.0 / n[ix.ravel()] / len(n)
        avg = w @ x[tr]
        std = np.sqrt(w @ (x[tr] - avg) ** 2)
        d = (x - avg) / np.where(std > 1.0e-9, std, 1.0)
        a = d[tr] * np.sqrt(w[:, None])
        b = (y[tr] - w @ y[tr]) * np.sqrt(w)
        eye = np.eye(a.shape[1])
        coef = np.linalg.solve(a.T @ a + 0.1 * eye, a.T @ b)
        other = np.linalg.lstsq(
            np.vstack((a, np.sqrt(0.1) * eye)), np.r_[b, np.zeros(len(eye))], rcond=None
        )[0]
        err = max(err, float(np.max(abs(coef - other))))
        pred[~tr] = np.clip(w @ y[tr] + d[~tr] @ coef, 0.0, 10.0)
    assert np.isfinite(pred).all() and err < 1.0e-9
    return pred, err


def fixture():
    actions = [
        [0, 0, "A", "speech", "one"],
        [0, 1, "B", "speech", "two"],
        [1, 0, "A", "idle", ""],
        [2, 0, "A", "speech", "late"],
    ]
    sample = prefix(actions, "A", "one goal")
    assert sample[0] == "one" and sample == prefix(
        [actions[0], actions[2]], "A", "one goal"
    )
    assert not prefix([], "A", "one goal")[0]
    g = np.repeat(np.arange(14), 10)
    v = np.tile([-1.0, 1.0], 70)
    x = np.ones((len(g), 2))
    y = 5 + 2 * v

    def check():
        return None

    p, e = predict(x, y, g, check)
    null, _ = predict(np.c_[x, 0 * v], y, g, check)
    good, _ = predict(np.c_[x, v], y, g, check)
    ix = np.random.default_rng(173).permutation(len(y))
    shuffled, _ = predict(np.c_[x, v][ix], y[ix], g[ix], check)
    assert np.allclose(p, null) and np.allclose(good[ix], shuffled)
    gain = float(np.mean((p - y) ** 2 - (good - y) ** 2))
    assert gain > 3.9
    return {
        "null": 0.0,
        "plant": gain,
        "solver": e,
        "prefix": True,
        "permutation": True,
    }


def encode(w, root, dest, texts, check):
    import torch
    from transformers import AutoModel, AutoTokenizer

    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    assert not torch.cuda.is_available()
    model = w.parent / "readers/models/minilm"
    reg = w.parent / "week-20261122/registration.json"
    assert lane.pin(reg) == REG
    pins = lane.read(reg)["models"]
    assert (
        lane.pin(model / "intake.json")
        == lane.read(root / "results/TP258-bind.json")["result"]["encoders"]["minilm"][
            "manifest"
        ]
    )
    for item in [
        "model.safetensors",
        "tokenizer.json",
        "tokenizer_config.json",
        "config.json",
    ]:
        assert lane.pin(model / item) == pins["base/" + item]
    tokenizer = AutoTokenizer.from_pretrained(
        model, local_files_only=True, trust_remote_code=False
    )
    tokenizer.padding_side = tokenizer.truncation_side = "right"
    encoder = (
        AutoModel.from_pretrained(
            model,
            use_safetensors=True,
            local_files_only=True,
            trust_remote_code=False,
            attn_implementation="eager",
        )
        .cpu()
        .eval()
    )

    @torch.inference_mode()
    def frozen(batch):
        v = tokenizer(
            batch, return_tensors="pt", truncation=True, padding=True, max_length=64
        )
        mask = v.attention_mask.unsqueeze(-1).float()
        z = (encoder(**v).last_hidden_state.float() * mask).sum(1) / mask.sum(1)
        return torch.nn.functional.normalize(z, dim=1).numpy()

    trial = "A short trial."
    assert np.allclose(
        frozen([trial])[0],
        frozen([trial, "A second trial for padding differences."])[0],
        atol=1e-5,
    )
    binding = digest(json.dumps(texts) + REG + CHECKSUMS[SOT][1])
    pins = []
    vectors = []
    sec = 0.0
    for i in range(0, len(texts), 32):
        check()
        f = dest / f"base-{i:06}.npz"
        if not f.exists():
            start = time.perf_counter()
            save(
                f,
                index=i,
                signature=binding,
                values=frozen(texts[i : i + 32]),
                seconds=time.perf_counter() - start,
            )
        with np.load(f, allow_pickle=False) as a:
            z = a["values"]
            assert a["signature"].item() == binding and int(a["index"]) == i
            assert z.shape == (min(32, len(texts) - i), 384) and np.allclose(
                np.linalg.norm(z, axis=1), 1.0
            )
            vectors.append(z)
            sec += float(a["seconds"])
        pins.append(lane.pin(f))
        lane.write(
            dest / "progress.json",
            {
                "stage": "prefix",
                "finished": i + len(z),
                "total": len(texts),
                "seconds": sec,
            },
        )
    return dict(zip(texts, np.vstack(vectors), strict=True)), {
        "count": len(pins),
        "batches": digest("".join(pins)),
        "signature": binding,
    }


def run(w, root, check):
    controls = fixture()
    receipt = lane.read(root / "dec23a-w22-audit.json")["units"][NEEDS[0]]["source"]
    source = root / "results" / (NEEDS[0] + ".json")
    assert lane.pin(source) == receipt
    prior = lane.read(source)["result"]
    assert prior["eligible"] and prior["exactRoleJoin"]
    raw = projection(SOT, check)
    roles = {
        (j["task"], j["environment"]): j["role"]
        for j in lane.read(raw / "hard_roles.json")["selection"]
    }
    links = defaultdict(list)
    with (raw / "task_episode_join.jsonl").open("rb") as f:
        for item in map(json.loads, f):
            assert item["role"] == roles[item["task"], item["environment"]]
            links[item["episode"], item["combination"], item["environment"]].append(
                item["role"]
            )
    examples = []
    seen = set()
    with (raw / "hard_panel.jsonl").open("rb") as f:
        for i, row in enumerate(map(json.loads, f)):
            if not i % 50:
                check()
            e = row["environment"]
            assert row["episode"] not in seen
            seen.add(row["episode"])
            for side in links.pop((row["episode"], row["combination"], e)):
                goal = row["goal_" + side]
                assert goal.strip()
                reply, plain = prefix(row["actions"], side, goal)
                target = float(row["scores_" + side]["goal"])
                assert 0 <= target <= 10
                examples.append((e, goal, reply, plain, target))
    assert (
        not links
        and len(examples) == prior["links"]
        and len(seen) == prior["coverage"]["matchedEpisodes"]
    )
    dest = root / UNIT
    dest.mkdir(exist_ok=True)
    items = sorted({s for e, g, t, x, y in examples for s in (g, t) if s})
    vectors, meta = encode(w, root, dest, items, check)
    env, goals, replies, plain, labels = zip(*examples, strict=True)
    groups = np.unique(env, return_inverse=True)[1].ravel()
    assert len(np.unique(groups)) == prior["environmentCount"]
    cos = np.array(
        [
            vectors[g] @ vectors[t] if t else 0.0
            for g, t in zip(goals, replies, strict=True)
        ]
    )
    y = np.asarray(labels)
    a, e = predict(np.array(plain), y, groups, check)
    b, f = predict(np.column_stack((plain, cos)), y, groups, check)
    losses = np.column_stack(((y - a) ** 2, (y - b) ** 2))
    block = np.stack([losses[groups == g].mean(0) for g in np.unique(groups)])
    paired = block[:, 0] - block[:, 1]
    draws = (
        np.random.default_rng(seed(UNIT + ":environment"))
        .choice(paired, (2000, len(paired)), replace=True)
        .mean(axis=1)
    )
    check()
    path = dest / "held.npz"
    save(path, y=y, plain=a, augmented=b, groups=groups, draws=draws, block=block)
    return {
        "eligible": True,
        "controls": controls,
        "parent": receipt,
        "heldPin": lane.pin(path),
        "audit": meta,
        "units": len(block),
        "items": len(y),
        "episodes": len(seen),
        "texts": len(items),
        "empty": replies.count(""),
        "parity": max(e, f),
        "mse": block.mean(axis=0).tolist(),
        "gain": float(paired.mean()),
        "improved": int((paired > 0).sum()),
        "draws": len(draws),
        "bounds": np.quantile(draws, [0.025, 0.975]).tolist(),
    }
