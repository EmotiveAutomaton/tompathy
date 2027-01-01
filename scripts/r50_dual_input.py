"""TP293 continuous branch. Reconstruct the exact partner clock before reading response outcomes."""

import hashlib
import json
import re

import numpy as np
import word_table_lane as lane
from r45_tp259_bind import read_file
from r46_features import batchwrite
from r47_laugh import roster
from r49_lock import seed as old_seed
from r49_partner import MARGIN, cues, split, strangers, verify_clock
from r49_projection import WEIGHT, encoder
from r49_studio import safe_stop
from r49_ticks import identify
from r50_diagnostics import inputs
from r50_live import layout
from r50_speech import receipt

LEXICON = (
    [
        "good",
        "great",
        "nice",
        "love",
        "happy",
        "glad",
        "thanks",
        "thank",
        "better",
        "best",
        "like",
        "beautiful",
        "amazing",
        "awesome",
        "wonderful",
        "yes",
        "agree",
        "enjoy",
        "excited",
    ],
    [
        "bad",
        "worse",
        "worst",
        "awful",
        "hate",
        "sad",
        "sorry",
        "angry",
        "scared",
        "fear",
        "horrible",
        "hard",
        "difficult",
        "wrong",
        "hurt",
        "upset",
        "lonely",
        "terrible",
        "worried",
    ],
    [
        "wow",
        "really",
        "very",
        "extremely",
        "totally",
        "absolutely",
        "excited",
        "amazing",
        "suddenly",
        "never",
        "always",
        "incredible",
        "terrified",
        "shocked",
        "god",
        "crazy",
        "unbelievable",
    ],
)


def progress(out, step, n, total):
    lane.write(
        out / "progress.json",
        {"unit": "TP293-dual", "step": step, "done": n, "total": total},
    )


def proxies(s):
    tokens = re.findall(r"\w+", s.casefold())
    return np.array(
        [sum(w in bank for w in tokens) / max(1, len(tokens)) for bank in LEXICON]
    )


def transcript(old, ordered, inventory, check):
    base, records, ids = roster(old, check)
    assert len(records) == len(inventory) == 1652
    texts = []
    prior = -1
    for i, line, start, stop in ordered["keys"]:
        if i != prior:
            check()
            rec = records[i]
            assert ids[rec["key"]][2] and i > prior
            lines = read_file(base, rec["files"]["transcript"]).splitlines()
            prior = i
        item = json.loads(lines[line])
        a, b, s = float(item["start"]), float(item["end"]), item["transcript"]
        j = len(texts)
        assert s.strip() and 0 <= a < b and b - a == ordered["seconds"][j]
        assert int(np.floor(b * 16000)) == ordered["endSample"][j]
        assert (
            start == int(np.ceil(4 * a))
            and stop == (ordered["endSample"][j] - MARGIN) // 4000
        )
        assert stop <= inventory[i][2] // 4000
        assert np.array_equal(cues(b - a, s), ordered["x"][j])
        texts.append(s)
    return texts


def joins(root, old, check):
    groups, fold, summary = layout(root)
    audit = receipt(old, "TP287-infoloss-audit")
    extract = receipt(old, "TP287-extract")
    prior = receipt(old, "TP287-swap-cal")
    index = old / "wave125/seamless/index.json"
    assert lane.pin(index) == extract["panels"]["seamless"]["index"]
    inventory = lane.read(index)
    table = identify(old, "seamless", inventory, audit, check)
    table.validate()
    with np.load(old / "strangers/matched.npz", allow_pickle=False) as rows:
        ordered = {
            key: rows[key]
            for key in ("keys", "endSample", "seconds", "groups", "folds", "x")
        }
    k = ordered["keys"]
    assert k.shape == (12444, 4) and np.unique(k[:, :2], axis=0).shape[0] == len(k)
    assert verify_clock(k, ordered["endSample"]) == prior["shortened"]
    assert np.array_equal(ordered["folds"], split(ordered["groups"]))
    assign = dict(
        zip(
            map(int, table.rows),
            zip(table.groups, table.folds, strict=True),
            strict=True,
        )
    )
    assert np.array_equal(
        np.array([assign[i] for i in k[:, 0]]),
        np.c_[ordered["groups"], ordered["folds"]],
    )
    stops = np.array([safe_stop(a, b, inventory[i][2]) for i, _, a, b in k])
    eligible = np.flatnonzero(stops > k[:, 2])
    path = old / "scrub" / audit["binding"] / "seamless.npz"
    assert lane.pin(path) == summary
    with np.load(path, allow_pickle=False) as z:
        assert np.array_equal(z["index"], eligible)
    assert (
        len(eligible) == 4982
        and np.array_equal(ordered["groups"][eligible], groups)
        and np.array_equal(ordered["folds"][eligible], fold)
    )
    return ordered, inventory, eligible, stops, prior


def donors(old, dst, ordered, idx, prior, check, out):
    g, f, t = [ordered[key][idx] for key in ("groups", "folds", "seconds")]
    pins = []
    full = []
    short = []
    for j in range(200):
        check()
        file = old / f"strangers/null-{j:03}.npz"
        pins.append(lane.pin(file))
        with np.load(file, allow_pickle=False) as row:
            a = row["donor"]
        assert len(a) == len(ordered["keys"]) and np.all(a >= 0)
        assert np.all(ordered["groups"][a] != ordered["groups"]) and np.array_equal(
            ordered["folds"][a], ordered["folds"]
        )
        b = strangers(g, f, t, np.random.default_rng(old_seed(f"TP287:swap:{j}")))
        assert np.all(g[b] != g) and np.array_equal(f[b], f)
        full.append(a)
        short.append(b.astype("i4"))
        if j % 20 == 19:
            progress(out, "duration matches", j + 1, 200)
    assert hashlib.sha256("".join(pins).encode()).hexdigest() == prior["chain"]
    batchwrite(dst, complete=np.stack(full), prefix=np.stack(short))


def run(root, out, check):
    check()
    _, outer = inputs(root)
    assert outer["maxP"] == 1
    old = root.parents[1] / "r49/dec30a"
    assert lane.pin(old / "continuation.json") == lane.read(root / "STAGE1")["previous"]
    ordered, inventory, idx, stops, prior = joins(root, old, check)
    donor = out / "donors.npz"
    donors(old, donor, ordered, idx, prior, check, out)
    texts = transcript(old, ordered, inventory, check)
    assert len(texts) == 12444
    plain = np.stack([proxies(s) for s in texts])
    encode = encoder(root.parents[1] / "readers/models/minilm", check)
    pins = []
    lengths = []
    for start in range(0, len(texts), 256):
        check()
        batch = texts[start : start + 256]
        x, n = encode(batch)
        assert (
            x.shape == (len(batch), 384)
            and np.isfinite(x).all()
            and np.allclose(np.linalg.norm(x, axis=1), 1)
        )
        dest = out / f"text-{start:05}.npz"
        batchwrite(dest, x=x, count=n, keys=ordered["keys"][start : start + len(batch)])
        pins.append(lane.pin(dest))
        lengths.extend(n.tolist())
        progress(out, "MiniLM", len(lengths), len(texts))
    del texts
    target = out / "aligned.npz"
    batchwrite(target, **ordered, meter=plain, eligible=idx, closed=stops)
    return {
        "matched": prior["matched"],
        "clock": prior["clock"],
        "manifest": lane.pin(target),
        "donors": lane.pin(donor),
        "text": pins,
        "encoder": WEIGHT,
        "segments": len(lengths),
        "over512": int(np.sum(np.asarray(lengths) > 512)),
        "eligible": len(idx),
        "windows": 32,
        "components": [27, 26],
        "prefix": int(np.sum(stops[idx] - ordered["keys"][idx, 2])),
        "outcomeRead": False,
        "live": False,
    }
