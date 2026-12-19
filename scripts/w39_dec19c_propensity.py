"""Does history predict anything beyond a writer's tendency to accept a menu?"""

import time
from collections import defaultdict

import numpy as np
import word_table_lane as lane
from w39_dec18b_selector import contrast, key, records
from w39_dec19c import CACHE, artifact, digest
from w39_dec19c_editor import PIN
from w39_dec19c_history import DEPTHS, losses

PARENT = "TP229-history"


def refs(w):
    assert fixture()
    a = lane.read(w / CACHE / "W195.json")
    assert a["state"]["released"] and not a["state"]["native"]
    proof = lane.read(w / CACHE / "195-followup-check.json")["results"][PARENT]
    folder = "cards/" + PARENT + "/"
    assert (
        lane.pin(w / folder / "result.json")
        == a["results"][PARENT]["pin"]
        == proof["source"]
    )
    parent = a["results"][PARENT]["value"]
    assert parent["parent"] == PIN == lane.pin(w / "cards/TP229-click/oof.npz")
    assert parent["forecastPins"] == proof["checked"]["forecasts"]
    assert proof["checked"]["shards"] == 4 * parent["sessions"]
    return [
        "cards/TP215-bind/menus.jsonl",
        "cards/TP215-bind/result.json",
        "cards/TP229-click/oof.npz",
        folder + "result.json",
        *[folder + f"prob-{label}.npz" for label in parent["forecastPins"]],
        CACHE + "/195-followup-check.json",
    ]


def collapse(cold, prior, reject, total):
    # Preserve the original relative odds of all five suggestions.
    a = 16 + reject / prior[:, 0]
    b = 16 + (total - reject) / prior[:, 1:].sum(1)
    p = cold * np.c_[a, np.repeat(b[:, None], 5, axis=1)]
    p /= p.sum(1, keepdims=True)
    p[total == 0] = cold[total == 0]
    np.testing.assert_allclose(p.sum(1), 1)
    np.testing.assert_allclose(
        p[:, 1:] / p[:, 1:].sum(1, keepdims=True),
        cold[:, 1:] / cold[:, 1:].sum(1, keepdims=True),
    )
    return p


def fixture():
    p = np.array([[0.5, 0.1, 0.1, 0.1, 0.1, 0.1]] * 3)
    q = collapse(p, p, np.array([0.0, 0.0, 4.0]), np.array([0.0, 4.0, 4.0]))
    np.testing.assert_allclose(q[:, 0], [0.5, 0.4, 0.6])
    # Exact expected scores for a known gate-only world and a position-specific rival.
    tilt = q[1].copy()
    tilt[1:] = [0.4, 0.05, 0.05, 0.05, 0.05]
    assert abs(tilt.sum() - 1) < 1.0e-12 and tilt[0] == q[1, 0]
    for truth, winner, loser in [(q[1], q[1], tilt), (tilt, tilt, q[1])]:
        assert truth @ np.log(winner) > truth @ np.log(loser)
    return True


def row(a, b, keep, u, t, labels):
    l, r = a[keep], b[keep]
    writer, task = u[keep], t[keep]
    nw, nt = len(np.unique(writer)), len(np.unique(task))
    first = [*labels, len(l), nw, nt]
    if nw < 11 or nt < 2:
        return first + [None] * 10
    test = contrast(l, r, writer, task, "TP229-propensity/" + "/".join(labels))
    # Recompute within-writer means on the remaining displays after deleting a prompt.
    changes = []
    for dropped in np.unique(task):
        ix = task != dropped
        _, inverse = np.unique(writer[ix], return_inverse=True)
        if len(np.unique(inverse)) < 11:
            return first + [None] * 10
        changes.append(
            float(
                (
                    np.bincount(inverse, weights=(l - r)[ix]) / np.bincount(inverse)
                ).mean()
            )
        )
    return [
        *first,
        float(l.mean()),
        float(r.mean()),
        test["gain"],
        *test["interval"],
        test["taskGain"],
        *test["taskInterval"],
        min(changes),
        max(changes),
    ]


def run(w, name, dest, check):
    assert fixture() and name == "TP229-propensity"
    base = w / "cards" / PARENT
    parent = lane.read(base / "result.json")
    proof = lane.read(w / CACHE / "195-followup-check.json")["results"][PARENT][
        "checked"
    ]
    rows = records(w)
    user = np.array([r["user"] for r in rows])
    task = np.array([r["task"] for r in rows])
    y = np.array([r["y"] for r in rows])
    requested = np.array([bool(r["requested"]) for r in rows])
    by = defaultdict(list)
    for i, r in enumerate(rows):
        by[r["user"], r["session"]].append(i)
    assert len(by) == parent["sessions"] and len(rows) == parent["displays"]
    with np.load(w / "cards/TP229-click/oof.npz", allow_pickle=False) as a:
        assert list(a["row"]) == [r["id"] for r in rows]
        prior, cold = a["prob"][:, 0], a["prob"][:, 1]
        bucket = a["folds"][:, 1]
    assert np.array_equal(bucket, [key("G72:" + s) % 5 for s in task])
    result = []
    cache = []
    files = []
    anchor = digest([lane.pin(__file__), name, proof["cache"], parent["forecastPins"]])

    def calc(label, own, accept):
        ordinary = losses(cold, y)
        binary = losses(accept, y)
        full = losses(own, y)
        np.testing.assert_allclose(ordinary[2], binary[2], atol=1.0e-10)
        np.testing.assert_allclose(
            ordinary[0] - binary[0], ordinary[1] - binary[1], atol=1.0e-10
        )
        out = []
        for part, group in [
            ("all", np.ones(len(y), bool)),
            ("requested", requested),
            ("other", ~requested),
        ]:
            check()
            for what, l, r, mask in [
                ("gate only vs cold", ordinary[0], binary[0], group),
                ("full vs gate only", binary[0], full[0], group),
                ("full vs gate only on acceptance", binary[1], full[1], group),
                ("choice given acceptance", binary[2], full[2], group & (y > 0)),
            ]:
                out.append(row(l, r, mask, user, task, [label, part, what]))
        return out

    # Build the same eligible earlier counts from the frozen session records, never from a later display.
    for depth in DEPTHS:
        label = str(depth or "all")
        size = np.zeros(len(y), int)
        reject = np.zeros(len(y), int)
        for j, idx in enumerate(by.values()):
            if j % 50 == 0:
                check()
            p = base / f"{label}-{j}.json"
            cache.append(lane.pin(p))
            v = lane.read(p)
            assert digest(v["value"]) == v["pin"]
            mine, _ = v["value"]
            if not mine:
                continue
            assert len(set(mine)) == len(mine) and (not depth or len(mine) == depth)
            r = rows[idx[0]]
            assert all(
                rows[k]["user"] == r["user"]
                and rows[k]["end"] < r["start"]
                and bucket[k] != bucket[idx[0]]
                for k in mine
            )
            size[idx] = len(mine)
            reject[idx] = int((y[mine] == 0).sum())
        saved = base / f"prob-{label}.npz"
        assert lane.pin(saved) == proof["forecasts"][label]
        with np.load(saved, allow_pickle=False) as a:
            assert np.array_equal(size > 0, a["eligible"])
            own = a["own"]
        accept = collapse(cold, prior, reject, size)
        path = dest / f"comparison-{label}.json"
        t = time.monotonic()
        data = artifact(
            path,
            digest([anchor, label]),
            lambda label=label, own=own, accept=accept: calc(label, own, accept),
        )
        result += data
        files.append([label, lane.pin(path), time.monotonic() - t])
        lane.write(
            dest / "progress.json", {"at": lane.now(), "saved": len(files), "total": 4}
        )
    assert digest(cache) == proof["cache"]
    return {
        "columns": [
            "depth",
            "scope",
            "comparison",
            "displays",
            "writers",
            "prompts",
            "rival",
            "candidate",
            "writer gain",
            "lo",
            "hi",
            "prompt gain",
            "lo task",
            "hi task",
            "drop min",
            "drop max",
        ],
        "rows": result,
        "parent": lane.pin(base / "result.json"),
        "files": files,
        "sourceCache": proof["cache"],
        "anchor": anchor,
    }


def audit(path, z, code):
    base = path.parent / PARENT
    parent = lane.read(base / "result.json")
    assert z["parent"] == lane.pin(base / "result.json")
    assert (
        z["sourceCache"]
        == lane.read(path.parent.parent / CACHE / "195-followup-check.json")["results"][
            PARENT
        ]["checked"]["cache"]
    )
    assert z["anchor"] == digest(
        [code, path.name, z["sourceCache"], parent["forecastPins"]]
    )
    table = []
    assert [r[0] for r in z["files"]] == ["1", "4", "8", "all"]
    for label, pin, _ in z["files"]:
        f = path / f"comparison-{label}.json"
        part = lane.read(f)
        assert lane.pin(f) == pin and part["key"] == digest([z["anchor"], label])
        assert digest(part["value"]) == part["pin"]
        table += part["value"]
    assert table == z["rows"] and len(table) == 48
    return {"files": len(z["files"]), "parent": z["parent"]}
