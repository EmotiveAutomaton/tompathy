"""TP229. Transport strictly earlier menu choices to a new task, with a missing-donor arm."""

from collections import defaultdict

import numpy as np
import word_table_lane as lane
from w39_dec18b_selector import contrast, key, records
from w39_dec19c import artifact, digest
from w39_dec19c_editor import PIN

DEPTHS = (1, 4, 8, None)
DAY = 86_400_000


def earlier(rows, pool, start, task_bucket, tasks):
    legal = [j for j in pool if rows[j]["end"] < start and tasks[j] != task_bucket]
    return sorted(legal, key=lambda j: rows[j]["open"], reverse=True)


def window(rows, legal, start, depth):
    """Do not break a tied clock at the history boundary by row order."""
    n = len(legal)
    if not n or (depth and n < depth):
        return None
    if (
        depth
        and n > depth
        and rows[legal[depth]]["open"] == rows[legal[depth - 1]]["open"]
    ):
        return None
    subset = legal[:depth]
    match = sorted(
        (
            rows[j]["task"],
            bool(rows[j]["requested"]),
            int((start - rows[j]["end"]) // DAY + 1).bit_length(),
        )
        for j in subset
    )
    return subset, (n.bit_length(), match)


def select(rows, by_user, people_fold, task_fold, row, depth):
    person, start = rows[row]["user"], rows[row]["start"]
    banned = task_fold[row]
    own = window(
        rows, earlier(rows, by_user[person], start, banned, task_fold), start, depth
    )
    if own is None:
        return [], []
    own_ids, target = own
    matches = []
    for user, idx in by_user.items():
        if people_fold[user] == people_fold[person]:
            continue
        history = earlier(rows, idx, start, banned, task_fold)
        if len(history).bit_length() != target[0]:
            continue
        candidate = window(rows, history, start, depth)
        if candidate and candidate[1] == target:
            matches.append(
                (key(f"TP229:donor:{rows[row]['session']}:{user}"), candidate[0])
            )
    return own_ids, min(matches)[1] if matches else []


def adjusted(p, prior, choices):
    # A fixed 16-choice prior, without using the target answers to tune it.
    if not len(choices):
        return p.copy()
    frequency = np.bincount(choices, minlength=6)
    q = p * (16.0 + frequency / prior)
    return q / q.sum(axis=-1, keepdims=True)


def losses(q, y):
    gate = -np.log(np.where(y == 0, q[:, 0], q[:, 1:].sum(1)))
    total = -np.log(q[np.arange(len(y)), y])
    return total, gate, total - gate


def fixture():
    def entry(u, task, t):
        return {
            "user": u,
            "session": u + str(t),
            "task": task,
            "requested": True,
            "start": t,
            "end": t + 2,
            "open": t + 1,
        }

    rows = [
        entry("a", "old", 1),
        entry("b", "old", 2),
        entry("a", "new", 4),
        entry("a", "old", 8),
        entry("a", "new", 10),
        entry("b", "old", 15),
        entry("c", "old", 3),
    ]
    users = {"a": [0, 2, 3, 4], "b": [1, 5], "c": [6]}
    args = rows, users, {"a": 0, "b": 1, "c": 0}, [0, 0, 1, 0, 1, 0, 0], 4
    assert select(*args, 1) == ([0], [1])
    assert select(*args, 4) == ([], [])
    rows[1]["requested"] = False
    assert select(*args, None) == ([0], [])
    assert window(rows, [0, 0], 10, 1) is None
    p = np.full((2, 6), 1 / 6)
    assert np.array_equal(p, adjusted(p, p, []))
    q = adjusted(p, p, [1, 1, 0])
    assert (q[:, 1] > q[:, 0]).all()
    np.testing.assert_allclose(q.sum(1), 1)
    total, gate, options = losses(q, np.array([0, 1]))
    np.testing.assert_allclose(total, gate + options)
    assert options[0] == 0
    who = np.array([str(i) for i in range(12)])
    report = summarize(
        np.ones(12, bool),
        np.tile(p, (6, 1)),
        np.tile(q, (6, 1)),
        np.tile([0, 1], 6),
        who,
        np.tile(["a", "b"], 6),
        ["1", "all", "history"],
    )
    assert report[0][10] > 0 and report[2][-1] is None
    assert all(len(row) == 15 for row in report)
    return True


def summarize(mask, rival, own, y, people, tasks, labels):
    if not mask.any():
        return [[*labels, "no support", 0, 0, 0, *([None] * 8)]]
    a = losses(rival[mask], y[mask])
    b = losses(own[mask], y[mask])
    out = []
    for i, metric in enumerate(["six-way", "gate", "conditional option"]):
        subset = y[mask] > 0 if i == 2 else np.ones(int(mask.sum()), bool)
        u, t = people[mask][subset], tasks[mask][subset]
        row = [*labels, metric, len(u), len(np.unique(u)), len(np.unique(t))]
        if len(np.unique(u)) < 11 or len(np.unique(t)) < 2:
            out.append([*row, *([None] * 8)])
            continue
        left, right = a[i][subset], b[i][subset]
        c = contrast(left, right, u, t, "TP229-history/" + "/".join(labels) + metric)
        out.append(
            [
                *row,
                float(left.mean()),
                float(right.mean()),
                c["gain"],
                *c["interval"],
                c["taskGain"],
                *c["taskInterval"],
            ]
        )
    return out


def run(w, name, dest, check):
    from w39_dec18b_trace import masks

    assert name == "TP229-history" and fixture()
    rows = records(w)
    path = w / "cards/TP229-click/oof.npz"
    assert (
        lane.pin(path) == PIN == lane.read(path.with_name("result.json"))["forecastPin"]
    )
    with np.load(path, allow_pickle=False) as z:
        assert z["row"].tolist() == [r["id"] for r in rows]
        prior, cold, folds = z["prob"][:, 0], z["prob"][:, 1], z["folds"]
    tr, dev, te, people, tasks = masks(rows)
    authors = {x: key("dec19c/author/" + x) % 5 for x in set(people)}
    author = np.array([authors[x] for x in people])
    prompt = np.array([key("G72:" + s) % 5 for s in tasks])
    assert np.array_equal(folds, np.c_[author, prompt])
    assert np.all(cold > 0) and np.all(prior > 0)
    np.testing.assert_allclose(cold.sum(1), 1)
    y = np.array([r["y"] for r in rows])
    sessions, by_user = defaultdict(list), defaultdict(list)
    for j, r in enumerate(rows):
        sessions[(r["user"], r["session"])].append(j)
        by_user[r["user"]].append(j)
    for idx in sessions.values():
        assert (
            len({(rows[k]["task"], rows[k]["start"], rows[k]["end"]) for k in idx}) == 1
        )
    # Verify each saved training prior against precisely the other people AND prompts.
    for i in range(5):
        for j in range(5):
            learn = (author != i) & (prompt != j)
            test = (author == i) & (prompt == j)
            f = (np.bincount(y[learn], minlength=6) + 1) / (learn.sum() + 6)
            np.testing.assert_allclose(
                prior[test], np.broadcast_to(f, prior[test].shape)
            )
    bind = digest(
        [lane.pin(__file__), PIN, lane.pin(w / "cards/TP215-bind/menus.jsonl")]
    )
    table, pins = [], {}
    for depth in DEPTHS:
        label = str(depth or "all")
        own, donor = cold.copy(), cold.copy()
        eligible, matched = np.zeros((2, len(rows)), dtype=bool)
        for pos, idx in enumerate(sessions.values()):
            if pos % 20 == 0:
                check()

            def choose(first=idx[0], depth=depth):
                return list(select(rows, by_user, authors, prompt, first, depth))

            mine, other = artifact(
                dest / f"{label}-{pos}.json", digest([bind, label, pos]), choose
            )
            if mine:
                eligible[idx] = True
                own[idx] = adjusted(cold[idx], prior[idx], y[mine])
            if other:
                assert (
                    len(mine) == len(other)
                    and not (author[other] == author[idx[0]]).any()
                )
                matched[idx] = True
                donor[idx] = adjusted(cold[idx], prior[idx], y[other])
        assert np.all(~matched | eligible)
        for part, group in [
            ("all", tr | dev | te),
            ("train", tr),
            ("calibration", dev),
            ("test", te),
        ]:
            check()
            for arm, keep, rival in [
                ("all incl cold", group, cold),
                ("history", group & eligible, cold),
                ("matched cold", group & matched, cold),
                ("matched donor", group & matched, donor),
            ]:
                table.extend(
                    summarize(keep, rival, own, y, people, tasks, [label, part, arm])
                )
        out = dest / f"prob-{label}.npz"
        with out.with_suffix(".tmp").open("wb") as stream:
            np.savez(stream, own=own, donor=donor, eligible=eligible, matched=matched)
        out.with_suffix(".tmp").replace(out)
        with np.load(out, allow_pickle=False) as z:
            for k, v in (
                ("own", own),
                ("donor", donor),
                ("eligible", eligible),
                ("matched", matched),
            ):
                assert np.array_equal(z[k], v)
        pins[label] = lane.pin(out)
        lane.write(
            dest / "progress.json",
            {"at": lane.now(), "saved": len(pins), "total": len(DEPTHS)},
        )
    return {
        "rows": table,
        "columns": [
            "depth",
            "former split",
            "rival scope",
            "loss",
            "displays",
            "people",
            "tasks",
            "rival mean",
            "own mean",
            "writer gain",
            "writer lo",
            "writer hi",
            "prompt gain",
            "prompt lo",
            "prompt hi",
        ],
        "parent": PIN,
        "displays": len(rows),
        "sessions": len(sessions),
        "forecastPins": pins,
    }
