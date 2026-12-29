"""Registered boundary follow-up and fixed-forecast shock sensitivity."""

import re

import numpy as np
import r46_glass as glass
import r46_multiparty as games
import r46_text as text
import r47_switch as frames
import word_table_lane as lane
from r47_games import boot
from r47_rooms import cache


def edge(root, check):
    path = root / "results/TP277-switch.json"
    original = lane.read(path)["result"]["sources"]
    for tag, r in original.items():
        assert all(z[0] == 22 for z in r["folds"])
        assert lane.pin(root / ("switch-" + tag + ".json")) == r["pin"]
    result = frames.run(root, check, wider=True)
    for tag, r in result["sources"].items():
        a, b = [root / (q + tag + ".json") for q in ["switch-", "switch-edge-"]]
        assert lane.pin(a) == original[tag]["pin"] and lane.pin(b) == r["pin"]
        assert all(r[k] == original[tag][k] for k in ["clips", "actors", "frames"])
        change = np.array(lane.read(b)) - np.array(lane.read(a))
        r["delta"] = frames.summarize(change[:, None], "TP277-ext-edge:" + tag)[0]
    result["parent"] = lane.pin(path)
    return result


def compare(loss, group, shock, key):
    assert len(group) == len(shock) == len(loss)
    _, g = np.unique(group, return_inverse=True)
    keep = ~shock
    n = np.bincount(g)
    m = np.bincount(g, weights=keep)
    both = m > 0
    if both.sum() < 11 or len(set(g[shock])) < 11:
        return {"held": "too few groups"}
    allrows = np.bincount(g, weights=loss)[both] / n[both]
    clean = np.bincount(g, weights=loss * keep)[both] / m[both]
    return {
        "kept": int(keep.sum()),
        "n": len(loss),
        "groups": int(both.sum()),
        "droppedGroups": int((~both).sum()),
        "bounds": boot(
            np.column_stack((allrows, clean, clean - allrows)), "shock-" + key
        ),
    }


def run(root, name, check):
    if name == "TP277-ext-edge":
        return edge(root, check)
    assert name == "TP276-ext-shock"
    parent = root / "results/TP276-rooms-w.json"
    panels = lane.read(parent)["result"]["panels"]
    old = root.parents[1] / "r46/dec26a"
    out = {}
    for key in ("C4", "B5", "wiki", "wiki-isolated", "multi"):
        check()
        dst = root / "rooms-w" / (key + ".npz")
        assert lane.pin(dst) == panels[key]["pin"]
        with np.load(dst, allow_pickle=False) as z:
            p, g, y, t = z["prediction"], z["group"], z["target"], z["test"]
        iso = None
        if key in {"C4", "B5"}:
            menu, expected, groups, *_ = games.collect(
                key, games.load_games(key, games.sources(old, key), check)
            )
            bank = games.PART + "-" + key
        elif key == "multi":
            menu, label, groups, _ = text.multi(check)
            expected = label["preference"]
            bank = "multi"
        else:
            menu, label, groups, (_, split) = text.wiki(old, check)
            expected = label["attack"]
            if key == "wiki-isolated":
                iso = split
                expected = expected[split]
                groups = groups[split]
            bank = "wiki"
        assert np.array_equal(expected, y) and np.array_equal(g, groups)
        cache(old, bank, menu)
        flag = np.array([bool(re.search(r"!|\b[A-Z]{3,}\b", r[0])) for r in menu])
        if bank == "wiki":
            flag = flag.reshape(-1, 2).any(1)
            if iso is not None:
                flag = flag[iso]
        f = root / ("opening-" + key + ".npy")
        with f.open("xb") as handle:
            np.save(handle, flag, allow_pickle=False)
        gain = glass.loss(y[t], p[:, 0]) - glass.loss(y[t], p[:, -1])
        out[key] = dict(compare(gain, g[t], flag[t], key), pin=lane.pin(f))
    return {
        "component": "W",
        "source": lane.pin(parent),
        "panels": out,
        "localOnly": True,
    }
