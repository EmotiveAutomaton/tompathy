"""TP274 workstation component. No third text, role, contact or participant features."""

import gzip
import json
import os
import re
from collections import Counter
from itertools import groupby
from pathlib import Path

import numpy as np
import r46_anchor as anchor
import r46_archive as archive
import r46_features as features
import r46_glass as glass
import word_table_lane as lane
from r46_lock import seed
from r46_text import plain
from r46_textproof import bank

UNIT = "TP274-r48-external-bench"
PART = "local-next-turn-v1"
DOC = Path("docs/exchange/r46/dec26a/EXTERNAL_TURNS.md")
PANELS = ("C4", "B5")
SPLITS = ("train", "val", "test")


def clean(s):
    if not isinstance(s, str):
        return ""
    return re.sub(
        r"(?i)\b[0-9a-f]{24,}\b|https?://\S+|www\.\S+|\S+@\S+|@\w+", "[reference]", s
    ).strip()


def triples(turns):
    for (x, a), (y, b), (z, _) in zip(turns, turns[1:], turns[2:]):
        if not (x and y and z) or x == y or y == z:
            continue
        pair = clean(a), clean(b)
        if all(pair):
            yield pair, int(x != z)


def game_turns(game):
    counts = Counter(game["player_tokens"])
    out = []
    for t in game["Dialogue"]:
        sp = t["speaker"]
        ok = t["roster_link"] is True and isinstance(sp, str) and counts[sp] == 1
        out.append((sp if ok else None, t["utterance"]))
    return out


def stac_turns(dialogue):
    out = []
    prev = None
    for order, group in groupby(dialogue["edus"], key=lambda u: u["turn_no"]):
        assert isinstance(order, int) and (prev is None or order > prev)
        prev = order
        group = list(group)
        speakers = {u["speaker"] for u in group}
        speaker = next(iter(speakers)) if len(speakers) == 1 else None
        out.append((speaker, " ".join(u["text"] for u in group)))
    return out


def required(key):
    if key == "C4":
        return {"linguistic_dialogues.jsonl.gz"}
    assert key == "B5"
    return {f"{s}__{k}.json" for s in ("Ego4D", "Youtube") for k in SPLITS}


def sources(root, key):
    assert key in PANELS
    rec = lane.read(root / "tp274-turns-release.json")["proofs"][key]
    assert rec["slug"] == archive.SLOTS[key] and rec["stagedPin"] is None
    base = Path(os.environ["SOUNDING_LINE_DATA_ROOT"]).resolve(strict=True)
    folder = base / "open" / rec["slug"]
    assert folder.resolve(strict=True) == folder
    manifest, pin = archive.indexed(folder / "MANIFEST.json")
    assert pin == rec["manifestPin"]
    files = {}
    for row in manifest["files"]:
        name = Path(row["path"]).name
        if name in required(key):
            assert name not in files
            files[name] = archive.checked(base, row, scope=folder)
    assert set(files) == required(key)
    return files


def load_games(key, files, check):
    seen = set()
    for name, file in sorted(files.items()):
        check()
        if key == "C4":
            with gzip.open(file, "rt", encoding="utf8") as f:
                for line in f:
                    d = json.loads(line)
                    token = d["game_key"], d["dialogue_id"]
                    assert token not in seen
                    seen.add(token)
                    yield token[0], None, stac_turns(d)
        else:
            split = SPLITS.index(name.split("__")[1].split(".")[0])
            for g in json.loads(file.read_bytes()):
                assert g["game_key"] not in seen
                seen.add(g["game_key"])
                yield g["game_key"], split, game_turns(g)


def collect(key, stream):
    rows, values, groups, part = [], [], [], {}
    possible = 0
    for game, split, turns in stream:
        assert game and part.setdefault(game, split) == split
        possible += max(len(turns) - 2, 0)
        for pair, y in triples(turns):
            rows.append(pair)
            values.append(y)
            groups.append(game)
    keys = sorted(set(groups), key=lambda k: (seed(PART + "/" + key + "/" + k), k))
    ids = {name: i for i, name in enumerate(keys)}
    g = np.asarray([ids[k] for k in groups], dtype=int)
    fold = g % 5 if key == "C4" else np.asarray([part[k] for k in groups], dtype=int)
    return rows, np.array(values, dtype=float), g, fold, possible, len(part)


def admissible(key, y, g, f):
    assert len(y) == len(g) == len(f) and np.isin(y, [0, 1]).all()
    if len(set(zip(g, f, strict=True))) != len(set(g)):
        raise ValueError("Game crossed partitions")
    test = f == 2 if key == "B5" else np.ones(len(g), bool)
    if len(set(g[test])) < 11 or set(f) != set(range(3 if key == "B5" else 5)):
        return False
    return all(len(set(y[f == i])) == 2 for i in set(f))


def fit(key, arms, y, g, f, check):
    if not admissible(key, y, g, f):
        raise ValueError("Insufficient games or variation")
    pred = np.full((len(y), 3), np.nan)
    for j, x in enumerate(arms):
        check()
        assert np.isfinite(x).all()
        if key == "B5":
            dev = glass.path(x, y, f == 0, f == 1)
            k = glass.loss(y[f == 1, None], dev).sum(0).argmin()
            pred[f == 2, j] = glass.path(x, y, f != 2, f == 2)[:, k]
        else:
            for h in range(5):
                check()
                pred[f == h, j] = glass.nested(x, y, f != h, f == h, f)
    return pred[f == 2] if key == "B5" else pred


def summarize(key, y, g, logits):
    assert logits.shape == (len(y), 3) and np.isfinite(logits).all()
    _, idx = np.unique(g, return_inverse=True)
    size = np.bincount(idx)
    assert len(size) >= 11 and np.all(size > 0)
    scores = np.zeros((len(size), 3))
    np.add.at(scores, idx, glass.loss(y[:, None], logits))
    scores /= size[:, None]
    gain = scores[:, 1] - scores[:, 2]
    rng = np.random.default_rng(seed(PART + "/" + key + "/games"))
    draws = rng.choice(gain, size=(2000, len(gain))).mean(1)
    return {
        "test": len(g),
        "games": len(size),
        "loss": scores.mean(0).tolist(),
        "gain": [float(gain.mean()), *np.quantile(draws, [0.025, 0.975]).tolist()],
    }


def panel(w, root, key, check, audit):
    rows, y, g, f, n, total = collect(key, load_games(key, sources(root, key), check))
    out = {
        "possible": n,
        "games": total,
        "kept": len(y),
        "excluded": n - len(y),
        "groups": len(set(g)),
    }
    if not admissible(key, y, g, f):
        return dict(out, held="Insufficient games or variation")
    name = PART + "-" + key
    folder = root / "glass" / name
    if not audit:
        features.encode(w, root, "W", name, rows, check)
    check()
    meta = lane.read(folder / "features.json")
    out["batches"] = bank(folder, meta)
    sig, lookup = anchor.signature(rows)
    assert meta["signature"] == sig
    with np.load(folder / "inputs.npz", allow_pickle=False) as z:
        ix = z["indices"]
        assert np.array_equal(ix, [[lookup[a], lookup[b]] for a, b in rows])
        base = z["base"].astype(float)
        end = base[[lookup[t] for t in features.ANCHORS]]
        d = end[::2] - end[1::2]
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        np.testing.assert_allclose(d, z["directions"], rtol=0, atol=1e-10)
        solo = z["glass"][ix].mean(1)
        room = base[ix].mean(1) @ d.T
    simple = np.array([plain(a) + plain(b) for a, b in rows])
    arms = [
        simple,
        np.column_stack((simple, solo)),
        np.column_stack((simple, solo, room)),
    ]
    assert [x.shape[1] for x in arms] == [8, 46, 51]
    path = folder / "turns.npz"
    test = f == 2 if key == "B5" else np.ones(len(y), bool)
    arrays = {"group": g, "fold": f, "target": y, "test": test}
    if not audit and not path.exists():
        features.batchwrite(path, **arrays, logits=fit(key, arms, y, g, f, check))
    with np.load(path, allow_pickle=False) as z:
        assert set(z.files) == set(arrays) | {"logits"}
        assert all(np.array_equal(z[k], v) for k, v in arrays.items())
        out["summary"] = summarize(key, y[test], g[test], z["logits"])
    check()
    return dict(out, forecast=lane.pin(path), features=meta)


def component(w, root, check, *, audit=False):
    assert os.name == "nt" and os.environ.get("CUDA_VISIBLE_DEVICES") == "-1"
    cfg = lane.read(root / "tp274-turns.json")
    assert cfg["unit"] == UNIT and cfg["part"] == PART and cfg["rules"] == lane.pin(DOC)
    assert cfg["release"] == lane.pin(root / "tp274-turns-release.json")
    assert cfg["operator"] == lane.pin(Path(__file__))
    assert cfg["features"] == lane.pin(Path(features.__file__))
    gate = lane.read(root / "TP271-proof.json")
    assert gate["eligible"] and gate["pin"] == anchor.CAL
    out = {}
    for key in PANELS:
        check()
        out[key] = panel(w, root, key, check, audit)
    return {
        "component": PART,
        "primary": False,
        "eligible": False,
        "localOnly": True,
        "panels": out,
        "rules": cfg["rules"],
    }
