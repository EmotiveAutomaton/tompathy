"""TP229-recency. Hold the amount of evidence fixed and change how recent it is."""

from collections import defaultdict

import numpy as np
import word_table_lane as lane
from w39_dec18b_selector import key, records
from w39_dec19c import CACHE, artifact, digest
from w39_dec19c_history import earlier, losses
from w39_dec19c_propensity import collapse, row
from w39_dec19c_propensity import refs as history_refs

SOURCE = "cards/TP229-propensity/result.json"
PAIRS = [("cold", "early"), ("cold", "recent"), ("early", "recent"), ("recent", "all")]


def refs(w):
    proof = lane.read(w / CACHE / "200-followup-check.json")["results"][
        "TP229-propensity"
    ]
    assert lane.pin(w / SOURCE) == proof["source"]
    assert lane.read(w / SOURCE)["parent"] == proof["checked"]["parent"]
    return [*history_refs(w), SOURCE]


def windows(rows, pool, start, fold, folds):
    seq = earlier(rows, pool, start, fold, folds)
    if len(seq) < 8 or any(
        rows[seq[i]]["open"] == rows[seq[i + 1]]["open"] for i in (3, len(seq) - 5)
    ):
        return None
    assert not set(seq[:4]).intersection(seq[-4:])
    return {"early": seq[-4:], "recent": seq[:4], "all": seq}


def fixture():
    rows = [{"open": j, "end": j} for j in range(11)]
    folds = [1] * 9 + [0, 1]
    v = windows(rows, range(11), 10, 0, folds)
    assert (
        v["early"] == [3, 2, 1, 0]
        and v["recent"] == [8, 7, 6, 5]
        and len(v["all"]) == 9
    )
    assert windows(rows, range(11), 7, 0, folds) is None
    rows[4]["open"] = 3
    assert windows(rows, range(11), 10, 0, folds) is None
    rows[4]["open"] = 5
    assert windows(rows, range(11), 10, 0, folds) is None
    p = np.array([[0.5, 0.1, 0.1, 0.1, 0.1, 0.1]] * 2)
    q = collapse(p, p, np.array([0, 4]), np.array([4, 4]))
    assert np.all(losses(p, np.array([1, 0]))[1] > losses(q, np.array([1, 0]))[1])
    return True


def run(w, name, dest, check):
    assert name == "TP229-recency" and fixture()
    rows = records(w)
    u = np.array([r["user"] for r in rows])
    t = np.array([r["task"] for r in rows])
    y = np.array([r["y"] for r in rows])
    requested = np.array([bool(r["requested"]) for r in rows])
    parent = lane.read(w / SOURCE)
    assert len(y) == 7334 and len(set(u)) == 60 and len(set(t)) == 20
    with np.load(w / "cards/TP229-click/oof.npz", allow_pickle=False) as a:
        assert list(a["row"]) == [r["id"] for r in rows]
        prior, cold, folds = a["prob"][:, 0], a["prob"][:, 1], a["folds"][:, 1]
    assert np.array_equal(folds, [key("G72:" + task) % 5 for task in t])
    people, sessions = defaultdict(list), defaultdict(list)
    for i, r in enumerate(rows):
        people[u[i]].append(i)
        sessions[u[i], r["session"]].append(i)
    keep = np.zeros(len(y), bool)
    stats = {k: np.zeros((2, len(y)), int) for k in ("early", "recent", "all")}
    for j, ((user, _), idx) in enumerate(sessions.items()):
        if j % 50 == 0:
            check()
        first = idx[0]
        assert len(set(t[idx])) == 1
        start = min(rows[i]["start"] for i in idx)
        past = windows(rows, people[user], start, folds[first], folds)
        if past is None:
            continue
        keep[idx] = True
        for kind, selected in past.items():
            stats[kind][0, idx] = (y[selected] == 0).sum()
            stats[kind][1, idx] = len(selected)
    errors = {"cold": losses(cold, y)[1]}
    for kind, (reject, count) in stats.items():
        errors[kind] = losses(collapse(cold, prior, reject, count), y)[1]
    source = lane.pin(w / SOURCE)
    anchor = digest([lane.pin(__file__), source, parent["anchor"]])
    table, files = [], []
    for scope, group in [
        ("all", keep),
        ("requested", keep & requested),
        ("other", keep & ~requested),
    ]:
        check()

        def compare(scope=scope, group=group):
            return [
                row(
                    errors[a],
                    errors[b],
                    group,
                    u,
                    t,
                    ["recency", scope, b + " vs " + a],
                )
                for a, b in PAIRS
            ]

        f = dest / (scope + ".json")
        table += artifact(f, digest([anchor, scope]), compare)
        files.append(lane.pin(f))
        lane.write(
            dest / "progress.json", {"at": lane.now(), "saved": len(files), "total": 3}
        )
    return {
        "columns": ["history", *parent["columns"][1:]],
        "rows": table,
        "parent": source,
        "files": files,
        "anchor": anchor,
        "eligible": int(keep.sum()),
        "excluded": int((~keep).sum()),
    }


def audit(path, z, code):
    f = path.parent / "TP229-propensity/result.json"
    assert z["parent"] == lane.pin(f)
    assert z["anchor"] == digest([code, z["parent"], lane.read(f)["anchor"]])
    rows = []
    for scope, pin in zip(["all", "requested", "other"], z["files"], strict=True):
        p = path / (scope + ".json")
        v = lane.read(p)
        assert lane.pin(p) == pin and v["key"] == digest([z["anchor"], scope])
        assert digest(v["value"]) == v["pin"]
        for r, (a, b) in zip(v["value"], PAIRS, strict=True):
            assert r[:3] == ["recency", scope, b + " vs " + a] and len(r) == 16
            assert r[6:] == [None] * 10 or (
                r[4] >= 11
                and r[5] >= 2
                and r[9] <= r[10]
                and r[12] <= r[13]
                and r[14] <= r[15]
            )
            rows.append(r)
    assert rows == z["rows"] and rows[0][3] == z["eligible"] == rows[4][3] + rows[8][3]
    assert z["eligible"] + z["excluded"] == 7334
    return {"files": len(z["files"]), "parent": z["parent"], "eligible": z["eligible"]}
