"""Grouped forum outcomes. Reuse audited input banks without text extraction or model calls."""

import hashlib
import json
import os
import zipfile
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r50_approval import apply
from r50_c1 import RIVALS, approval_x, fit, geometry, summary
from r50_lock import seed

HEAD = "35a95cac10fd33d6ea1675301aa62644c62ac6067fdce9e2bdab8718e80efbc6"


def approval(root):
    src = lane.read(root / "jan01a-b08-verified.json")
    rec, pin = src["results"]["TP296-awry"]
    assert (
        src["ok"]
        and not src["running"]
        and src["released"]["owner"] == rec["owner"] == src["launch"]["owner"]
    )
    assert pin == HEAD and src["plan"]["component"] == "approval-head"
    assert rec["plan"] == src["launch"]["plan"] and rec["unit"] == "TP296-awry"
    apply(rec["result"], np.zeros((1, 22)))
    return rec["result"]


def folds(keys, label):
    assert len(keys) % 2 == 0 and all(x is not None and str(x).strip() for x in keys)
    parent = {}

    def find(i):
        parent.setdefault(i, i)
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for a, b in zip(keys[::2], keys[1::2], strict=True):
        parent[find(b)] = find(a)
    groups = np.unique([find(k) for k in keys], return_inverse=True)[1]
    idx = sorted(np.unique(groups), key=lambda j: seed(f"TP296:{label}:{j}"))
    split = {k: i % 5 for i, k in enumerate(idx)}
    fold = np.asarray([split[k] for k in groups])
    assert np.array_equal(groups[::2], groups[1::2])
    assert len(set(zip(keys, fold))) == len(set(keys)) and len(idx) > 10
    return groups, fold


def wiki(root, check):
    from r45_tp258_wiki import AW, openings

    name = "conversations-gone-awry-corpus"
    path = (
        Path(os.environ["SOUNDING_LINE_DATA_ROOT"])
        / "open"
        / name
        / "raw"
        / (name + ".zip")
    )
    rows = openings(check)
    assert len(rows) == 3428 and lane.pin(path) == AW
    old = root.parents[1] / "r45/dec23a"
    order = lane.read(old / "results/TP258-wiki.json")["result"]["order"]
    assert (
        hashlib.sha256(json.dumps(rows, ensure_ascii=False).encode()).hexdigest()
        == order
    )
    with zipfile.ZipFile(path) as f:
        info = json.loads(f.read(name + "/conversations.json"))
    keys = [info[x[0]]["page_id"] for x in rows]
    labels = [info[x[0]]["conversation_has_personal_attack"] for x in rows]
    assert all(a[1] == b[1] for a, b in zip(rows[::2], rows[1::2], strict=True))
    return [(a, b) for _, _, a, b in rows], np.asarray(labels, float), keys


def cmv(check):
    from r45_archive25 import CMV, projection
    from r45_tp258_ext_awry import convert

    path = projection(CMV, check) / "opening_pairs.jsonl"
    with path.open("rb") as f:
        panel = list(map(json.loads, f))
    texts, _, y, _ = convert(panel, check)
    pairs = list(zip(texts[::2], texts[1::2], strict=True))
    lookup = {(r["opening"], r["reply"]): r for r in panel}
    assert len(lookup) == len(pairs) == 5136
    rows = [lookup[t] for t in pairs]
    assert all(
        a["pair"] == b["pair"] for a, b in zip(rows[::2], rows[1::2], strict=True)
    )
    labels = np.array([r["has_removed_comment"] for r in rows], float)
    assert np.array_equal(labels[::2], y)
    return pairs, labels, [r["thread"] for r in rows]


def fixture(check):
    rng = np.random.default_rng(seed("TP296:binary-group"))
    groups, f = folds([i // 2 for i in range(160)], "probe")
    assert np.array_equal(groups, np.arange(160) // 2)
    pairs = [("sample", f"word{i % 17} term{i % 23}") for i in range(160)]
    x = geometry(pairs, rng.normal(size=(160, 2, 38)))
    y = np.tile([0.0, 1.0], 80)
    ex = rng.normal(size=len(y))
    a = fit(pairs, x, y, f, "fixture", check, external=ex)
    b = fit(pairs, x, np.where(f == 0, 1 - y, y), f, "fixture", check, external=ex)
    np.testing.assert_allclose(a["pred"][f == 0], b["pred"][f == 0], rtol=0, atol=1e-11)


def panel(root, out, name, head, check):
    from r47_rooms import cache
    from r50_cheng import save

    label = "awry-" + name
    rows, y, keys = wiki(root, check) if name == "wiki" else cmv(check)
    assert set(y) == {0, 1} and (y[::2] + y[1::2] == 1).all()
    groups, fold = folds(keys, label)
    old = root.parents[1] / "r46/dec26a"
    glass, _, pin = cache(old, "private-forum" if name == "cmv" else name, rows)
    x = geometry(rows, glass)
    if name == "wiki":
        receipt = root / "jan01a-w19-verified.json"
        assert (
            lane.pin(receipt)
            == "b357c549a659b8a0c757419eee16f6dad8b1aecb6fda1a7b1e8c0751e0163324"
        )
        previous = lane.read(receipt)
        assert previous["nativeExited"] and not previous["ok"]
        assert previous["plan"]["scripts"]["r50_c1.py"] == lane.pin(
            Path(__file__).with_name("r50_c1.py")
        )
        source = root / "jan01a-w19/awry-wiki.npz"
        assert (
            lane.pin(source)
            == "2a40c1945653d3f4b74bbedd8705018eab8c7ba50587d670be69f9c32467dd0b"
        )
        with np.load(source, allow_pickle=False) as z:
            for k, arr in (("fold", fold), ("y", y), ("groups", groups)):
                assert np.array_equal(z[k], arr)
            pred = {k: z[k] for k in ("y", "pred", "proxy", "fold", "loss", "scale")}
            assert np.isfinite(pred["pred"]).all() and pred["pred"].shape == (3428, 4)
            np.testing.assert_allclose(
                pred["proxy"], apply(head, approval_x(x)), rtol=0, atol=1e-12
            )
            result, draws = summary(pred, groups, label, check)
            assert np.array_equal(draws, z["draws"])
        result["pin"] = lane.pin(source)
        result["block"] = "jan01a-w19"
    else:
        pred = fit(rows, x, y, fold, label, check, external=apply(head, approval_x(x)))
        result, draws = summary(pred, groups, label, check)
        result["pin"] = save(out, label, pred, groups, draws)
        result["block"] = out.name
    margin = (pred["pred"][::2] - pred["pred"][1::2]) * (y[::2] * 2 - 1)[:, None]
    result.update(
        pairs=len(margin),
        folds=np.bincount(fold).tolist(),
        sourceKeys=len(set(keys)),
        features=pin,
        concordance=(0.5 + 0.5 * np.sign(margin)).mean(0).tolist(),
    )
    return result


def run(root, out, check):
    fixture(check)
    head = approval(root)
    result = {}
    for name in ("wiki", "cmv"):
        check()
        result[name] = panel(root, out, name, head, check)
    return {"panels": result, "columns": list(RIVALS), "approval": HEAD}
