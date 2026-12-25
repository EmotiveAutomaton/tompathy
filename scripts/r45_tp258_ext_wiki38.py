"""Complete the 38-score comparison on the frozen Wikipedia pairs only."""

import hashlib
import time
from pathlib import Path

import numpy as np
import r45_awry_transfer as op
import r45_wiki_probe as probe
import word_table_lane as lane
from r45_tp251 import save
from r45_tp258_ext_speakers import fixture, isolated, roster, support
from r45_tp258_wiki import openings
from r45_tp266_multipref_dices import PARAMS, REG

HOST = "W"
UNIT = "TP258-ext-wiki38"
PARENTS = {
    "TP258-cal": "b6999aaf609a5ef25bfcadf9c995f8f02f2c4c39299a3b6357dd49fe756480af",
    "TP258-wiki-audit": "47b9fc31d36fd6b8e621de5fe35e778aeaafb1990ce21a4d894088e5f80258f9",
    "TP258-wiki-layers": "8f25ce02803bf16043412faef694eb015dd52316bf092d1d5216e85ff23aa32b",
    "TP258-ext-speakers": "829df0a6f495c16af46889464b1d0cc064137d289aab61599c51e713d2f5edc7",
}
NEEDS = tuple(PARENTS)


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


def worry(w, dest, texts, signature, check):
    import torch
    from transformers import AutoModel, AutoTokenizer

    assert not torch.cuda.is_available()
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    base = w.parent / "week-20261122"
    assert lane.pin(base / "registration.json") == REG
    pins = lane.read(base / "registration.json")["models"]
    folder = base / "TP58-candidate-b/payload/models"
    for f in (
        "worry/model.safetensors",
        "worry/config.json",
        "worry/tokenizer.json",
        "worry.npz",
    ):
        assert lane.pin(folder / f) == pins[f]
    with np.load(folder / "worry.npz", allow_pickle=False) as a:
        wt, bias = a["weights"], a["bias"]
    tok = AutoTokenizer.from_pretrained(
        folder / "worry", local_files_only=True, trust_remote_code=False
    )
    model = (
        AutoModel.from_pretrained(
            folder / "worry",
            local_files_only=True,
            trust_remote_code=False,
            use_safetensors=True,
            attn_implementation="eager",
        )
        .cpu()
        .eval()
    )

    @torch.inference_mode()
    def forecast(batch):
        tokens = tok(
            batch, max_length=64, truncation=True, padding=True, return_tensors="pt"
        )
        x = (
            lane.core.pooled(
                model(**tokens).last_hidden_state, tokens.attention_mask, torch
            )
            .cpu()
            .numpy()
        )
        return (x @ wt.T + bias).ravel()

    probe_text = "A short trial."
    err = float(
        abs(
            forecast([probe_text])[0]
            - forecast([probe_text, "A different, slightly longer one."])[0]
        )
    )
    assert err < 1e-4
    out = []
    filepins = []
    sec = 0.0
    for i in range(0, len(texts), 32):
        check()
        path = dest / f"worry-{i:06d}.npz"
        if not path.exists():
            t = time.perf_counter()
            values = forecast(texts[i : i + 32])
            save(
                path,
                values=values,
                index=i,
                signature=signature,
                seconds=time.perf_counter() - t,
            )
        with np.load(path, allow_pickle=False) as batch:
            a = batch["values"]
            assert int(batch["index"]) == i and batch["signature"].item() == signature
            assert a.shape == (min(len(texts) - i, 32),) and np.isfinite(a).all()
            out.append(a)
            sec += float(batch["seconds"])
        filepins.append(lane.pin(path))
        lane.write(
            dest / "progress.json",
            {
                "stage": "worry",
                "seconds": sec,
                "finished": i + len(a),
                "total": len(texts),
            },
        )
    return np.concatenate(out), {
        "seconds": sec,
        "batchDelta": err,
        "batches": digest("".join(filepins)),
        "count": len(filepins),
    }


def projections(root, z):
    src = lane.read(root / "tp266-param-return.json")
    assert src["source"] == PARAMS and src["bytes"] == 28096 and src["noRows"]
    arrays = []
    for key in ["center.npy", "coef.npy", "offset.npy"]:
        p = root / "tp266-appraisal" / key
        assert lane.pin(p) == src["files"][key][1]
        arrays.append(np.load(p, allow_pickle=False))
    center, coef, offset = arrays
    assert z.shape[-1] == 384 and coef.shape == (384, 8)
    return (z - center) @ coef + offset


def pair_differences(x):
    return x[::2].mean(axis=1) - x[1::2].mean(axis=1)


def folds(raw, y, fold, check, dest=None):
    logits = np.full((len(y), 5), np.nan)
    shifts = np.full((len(y), 2), np.nan)
    audits = []
    for i in range(5):
        check()
        test = fold == i
        tr = ~test
        source = tuple(r[tr] for r in raw) + (y[tr], (fold[tr] - i - 1) % 5)
        target = tuple(r[test] for r in raw)
        logits[test], shifts[test], a = op.score(source, target, check)
        audits.append(a)
        if dest:
            lane.write(
                dest / "progress.json",
                {"stage": "folds", "finished": i + 1, "total": 5},
            )
    assert np.isfinite(logits).all() and np.isfinite(shifts).all()
    return logits, shifts, audits


def known(check):
    fixture()
    a = op.fixture(check)
    rng = np.random.default_rng(238117)
    x, g, m = (rng.normal(size=(300, d)) for d in (46, 38, 4))
    y = (x[:, 0] + g[:, 0] > 0).astype(int)
    out, _, _ = folds((x, g, m), y, np.arange(300) % 5, check)
    pred = out[:, op.ARMS.index("hybrid")] > 0
    a["fiveFold"] = float(np.mean(pred == y))
    assert a["fiveFold"] > 0.75
    return a


def run(w, root, check):
    control = known(check)
    for name, pin in PARENTS.items():
        assert lane.pin(root / "results" / (name + ".json")) == pin
    record = probe.read(root, "TP258-wiki")
    assert (
        record["encoders"]["minilm"]["pin"]
        == probe.read(root, "TP258-wiki-audit")["audit"]["minilm"]["pin"]
    )
    keys = root / "wiki-pair-keys.npz"
    assert lane.pin(keys) == probe.read(root, "TP258-wiki-audit")["pin"]
    with np.load(keys, allow_pickle=False) as a:
        y, fold, plain = a["y"], a["fold"], a["plain"]
        assert a["order"].item() == record["order"] and np.array_equal(
            a["indices"], 2 * np.arange(1714)
        )
    groups = roster(fold, y, record, check)
    mask = isolated(groups)
    counts = support(groups, mask)
    assert counts == [1509, 3057] and mask.sum() == 445
    z, ids, cache = probe.states(root, "minilm", check)
    rows = openings(check)
    assert ids == [r[0] for r in rows]
    states = z[:, :, -1].astype(float)
    del z
    channels, tags = probe.targets(w, root, states)
    states = states / np.linalg.norm(states, axis=2, keepdims=True)
    app = projections(root, states)
    dest = root / UNIT
    dest.mkdir(exist_ok=True)
    signature = digest(
        lane.pin(Path(__file__)) + record["order"] + cache + REG + PARAMS
    )
    values, meta = worry(
        w, dest, [s for row in rows for s in row[2:]], signature, check
    )
    scores = np.concatenate((channels, tags, values.reshape(-1, 2, 1), app), axis=2)
    g = pair_differences(scores)
    assert (
        g.shape == (1714, 38)
        and np.all(g.std(axis=0) > 1e-8)
        and np.unique(g, axis=1).shape[1] == 38
    )
    x = pair_differences(states)
    logits, shifts, audits = folds((x, g, plain), y, fold, check, dest)
    table, draws = op.gain(logits, y, "wiki-all", check)
    sub, isolated_draws = op.gain(logits[mask], y[mask], "wiki-isolated", check)
    path = dest / "held.npz"
    save(
        path,
        logits=logits,
        shifts=shifts,
        mask=mask,
        labels=y,
        folds=fold,
        draws=draws,
        isolated=isolated_draws,
    )
    return {
        "eligible": True,
        "controls": control,
        "audit": meta,
        "allPairs": table,
        "isolated": sub,
        "arms": list(op.ARMS),
        "pairs": len(y),
        "people": sum(counts),
        "isolatedPairs": int(mask.sum()),
        "isolatedPeople": counts[0],
        "draws": 2000,
        "shift": shifts.mean(0).tolist(),
        "foldChecks": audits,
        "width": 38,
        "signature": signature,
        "cache": cache,
        "parameters": PARAMS,
        "parents": PARENTS,
        "heldPin": lane.pin(path),
    }
