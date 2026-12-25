"""A prespecified speaker-isolation sensitivity of the saved Wikipedia pair scores."""

import hashlib
import json
import os
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r45_stats import compare, interval
from r45_tp258_wiki import AW, openings

HOST = "W"
NEEDS = ("TP258-wiki-layers", "TP258-wiki-audit", "TP258-cal")
TAGS = ("minilm", "base", "qwen", "smol", "achievement", "affiliation", "power")
PLAN = "87c0dd69b82b54a412241496636b9c4d68554314685d35902d10db3e91c51e17"


def isolated(groups):
    names = [set(a) | set(b) for a, b in groups]
    count = Counter(k for pair in names for k in pair)
    return np.array([all(count[k] == 1 for k in pair) for pair in names], dtype=bool)


def support(groups, mask):
    allkeys = []
    for choose in (mask, ~mask):
        people = [set(), set()]
        if choose.sum() < 11:
            return None
        for i in np.flatnonzero(choose):
            for side in (0, 1):
                people[side].update(groups[i][side])
        if min(map(len, people)) < 11:
            return None
        allkeys.append(people[0] | people[1])
    assert not allkeys[0] & allkeys[1]
    return [len(x) for x in allkeys]


def contrasts(y, base, pred):
    signed = 2 * y.astype(float) - 1
    ll = -np.logaddexp(0, -signed[:, None, None] * pred[:, [2, 5], :])
    ref = -np.logaddexp(0, -signed * base)
    return np.stack(
        (
            ll[:, :, 0] - ref[:, None],
            ll[:, :, 1] - ref[:, None],
            ll[:, :, 1] - ll[:, :, 0],
        ),
        axis=-1,
    ).reshape(len(y), 6)


def fixture():
    assert isolated(
        [(("u", "v"), ("u", "s")), (("a", "b"), ("c", "d")), (("a", "z"), ("e", "t"))]
    ).tolist() == [True, False, False]
    groups = [((i,), (i + 100,)) for i in range(24)]
    groups[11:] = [((i,), ("common",)) for i in range(11, 24)]
    assert support(groups, isolated(groups)) is None
    groups[11:] = [((i,), ("common", i + 100)) for i in range(11, 24)]
    assert support(groups, isolated(groups)) == [22, 27]
    y = np.arange(24) % 2
    x = np.zeros((24, 6, 2))
    z = np.zeros(24)
    assert not contrasts(y, z, x).any()
    x[:, 2, 0] = 2 * y - 1
    x[:, 5, 1] = 1 - 2 * y
    r = contrasts(y, z, x)
    assert (r[:, 0] > 0).all() and (r[:, 4] < 0).all()
    assert np.allclose(r[:, [2, 5]], r[:, [1, 4]] - r[:, [0, 3]])
    assert np.allclose(r, contrasts(1 - y, -z, -x))


def roster(fold, y, receipt, check):
    rows = openings(check)
    assert (
        len(rows) == 3428
        and hashlib.sha256(json.dumps(rows, ensure_ascii=False).encode()).hexdigest()
        == receipt["order"]
    )
    ids = {row[0] for row in rows}
    name = "conversations-gone-awry-corpus"
    p = (
        Path(os.environ["SOUNDING_LINE_DATA_ROOT"])
        / "open"
        / name
        / "raw"
        / (name + ".zip")
    )
    assert lane.pin(p) == AW
    history = defaultdict(list)
    with zipfile.ZipFile(p) as archive, archive.open(name + "/utterances.jsonl") as f:
        for i, u in enumerate(map(json.loads, f)):
            if i % 500 == 0:
                check()
            key = u["conversation_id"]
            if key in ids and not u["meta"]["is_section_header"]:
                history[key].append((u["timestamp"], i, u["speaker"]))
    speakers = [tuple(k[2] for k in sorted(history[row[0]])[:2]) for row in rows]
    assert all(len(set(t)) == 2 and all(t) for t in speakers)
    groups = []
    sf = defaultdict(set)
    for i, first in enumerate(y):
        a, b = speakers[2 * i : 2 * i + 2]
        groups.append((b, a) if first else (a, b))
        for k in a + b:
            sf[k].add(fold[i])
    assert len(sf) == 4566 and sum(len(f) > 1 for f in sf.values()) == 652
    return groups


def saved(root, m, tag, idx, fold, y, base, check):
    files = []
    total = np.zeros((len(y), 6))
    error = 0.0
    assert m["ranks"][2] == 38 and len(m["ranks"]) == 6
    for k, layer in enumerate(m["layers"], 1):
        assert layer["layer"] == k
        check()
        pred = np.full((len(y), 6, 2), np.nan)
        for i in range(5):
            path = root / "wiki-probes" / f"{tag}-{k}-{i}.npz"
            files.append(lane.pin(path))
            with np.load(path, allow_pickle=False) as f:
                assert np.array_equal(f["idx"], idx[fold == i])
                pred[fold == i] = f["prediction"]
        assert np.isfinite(pred).all()
        delta = contrasts(y, base, pred)
        ref = np.asarray(layer["statistics"])[[2, 8, 14, 5, 11, 17], 0]
        error = max(error, float(np.max(abs(delta.mean(0) - ref))))
        total += delta
    assert (
        len(files) == m["folds"]
        and hashlib.sha256("".join(files).encode()).hexdigest() == m["output"]
    )
    assert error < 1e-10
    return total / len(m["layers"]), error


def run(w, root, check):
    fixture()
    src = root / "results/TP258-wiki-layers.json"
    parent = lane.read(src)
    audit = lane.read(root / "dec23a-w15-ordered.json")
    assert parent["block"] == "dec23a-w15" and parent["plan"] == audit["plan"] == PLAN
    assert (
        lane.pin(src) == audit["sourceReceiptPin"]
        and audit["verified"]
        and audit["folds"] == 730
    )
    keys = root / "wiki-pair-keys.npz"
    assert (
        lane.pin(keys)
        == lane.read(root / "results/TP258-wiki-audit.json")["result"]["pin"]
    )
    receipt = lane.read(root / "results/TP258-wiki.json")["result"]
    with np.load(keys, allow_pickle=False) as f:
        idx, y, fold = f["indices"], f["y"], f["fold"]
        assert f["order"].item() == receipt["order"] and np.array_equal(
            idx, 2 * np.arange(1714)
        )
    groups = roster(fold, y, receipt, check)
    mask = isolated(groups)
    counts = support(groups, mask)
    out = {
        "eligible": counts is not None,
        "parentPin": audit["sourceReceiptPin"],
        "pairs": len(y),
    }
    if counts is None:
        return out
    plain = root / "wiki-probes/plain.npz"
    assert lane.pin(plain) == audit["plain"]
    with np.load(plain, allow_pickle=False) as f:
        base = f["values"]
    models = parent["result"]["models"]
    assert set(models) == set(TAGS)
    totals = []
    errors = []
    for tag in TAGS:
        delta, error = saved(root, models[tag], tag, idx, fold, y, base, check)
        totals.append(delta)
        errors.append(error)
    x = np.mean(totals, axis=0)
    m, b = compare(x[mask], idx[mask], "TP258:ext-speakers")
    out.update(
        isolatedPairs=int(mask.sum()),
        isolatedSpeakers=counts[0],
        remainingSpeakers=counts[1],
        contrasts=[
            "linear minus plain",
            "nonlinear minus plain",
            "nonlinear minus linear",
        ],
        widths=[38, "full"],
        reference=x.mean(0).tolist(),
        mean=m.tolist(),
        interval=interval(m, b)[0].T.tolist(),
        draws=len(b),
        parity=max(errors),
    )
    return out
