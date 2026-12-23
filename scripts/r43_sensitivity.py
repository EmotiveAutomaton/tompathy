"""W-only sensitivity checks using the existing controls and pinned inputs."""

import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import r43_event as event
import r43_extensions as first
import r43_tempo as tempo
import r43_trade as trade
import word_table_lane as lane
from r43_lock import seed

RULE = "ea1c3f62dba3b5083702d2fec8908cb98a57a50727e02807ac1901a72e44f702"
PARENTS = {
    "TP241-ask": "d2338b8994f3474bd8e90c8b7739043df8c112a899d05aaae1596ba1ab8f328c",
    "TP243-opening": "eec8318999567b34624cc378a67001680a75a7ce73a81a655ef05d7cd784d1f0",
}


def allocation(p, y, claims, reverse):
    step = -1 if reverse else 1
    beliefs = first.answers(p[:, ::step], claims[:, ::step])
    return np.stack(
        [first.pay(trade.propose(b), y[:, ::step])[:, ::step] for b in beliefs]
    )


def gains(scores):
    # axes are condition, dialogue, role, declaration (truth first)
    return scores.max(-1) - scores[..., 0]


def negotiation_check():
    scores = np.array([[[[11, 10, 9], [13, 13, 12]], [[4, 7, 2], [10, 9, 12]]]])
    np.testing.assert_array_equal(gains(scores), [[[0, 0], [3, 2]]])
    y = np.arange(36).reshape(18, 2) % 6
    p = np.full((18, 2, 6), 1 / 6)
    normal = allocation(p, y, first.TOP[y], False)
    swapped = allocation(p[:, ::-1], y[:, ::-1], first.TOP[y][:, ::-1], True)
    np.testing.assert_array_equal(normal, swapped[:, :, ::-1])
    np.testing.assert_array_equal(normal[0], normal[1])


def negotiation(root, check, parent):
    negotiation_check()
    path = root / "TP241-forecasts.npz"
    assert lane.pin(path) == parent["forecasts"]
    with np.load(path, allow_pickle=False) as z:
        mask = (z["actual"] >= 0).all(1)
        assert mask.sum() == 389 and len(mask) == 396
        p, y = z["p"][-1, mask], z["y"][mask]
    by = trade.draws(len(y), "TP241-incentives")
    true = first.TOP[y]
    base = np.stack([allocation(p, y, true, rev) for rev in [False, True]])
    delta = np.stack([first.objective(b) - first.objective(a) for a, b in base])
    np.testing.assert_allclose(
        delta[0].mean(0),
        np.array(parent["conditions"]["1.0"]["combinedVsAnswers"])[:, 0],
        atol=1e-10,
    )
    scores = np.empty((2, len(y), 2, 3))
    scores[:, :, :, 0] = base.mean(0)
    for side in range(2):
        for skip in (1, 2):
            check()
            stated = true.copy()
            stated[:, side] = (true[:, side] + skip) % 3
            both = np.stack([allocation(p, y, stated, rev) for rev in [False, True]])
            scores[:, :, side, skip] = both.mean(0)[:, :, side]
    benefit = gains(scores)
    stats = {}
    for key, g in zip(["answers", "combined"], benefit, strict=True):
        yes = (g > 0).any(1).sum()
        no = (g == 0).any(1).sum()
        stats[key] = {
            "points": trade.stats(g.mean(1), by),
            "share": trade.stats((g > 0).mean(1), by) if min(yes, no) >= 11 else None,
        }
    return {
        "agreements": len(y),
        "textAdded": {
            "original": first.paired(delta[0], by),
            "reversed": first.paired(delta[1], by),
            "balanced": first.paired(delta.mean(0), by),
        },
        "incentives": stats,
    }


def joined(text):
    keep = []
    for line in text.splitlines():
        line = line.strip()
        if re.match(r"^(?:--(?:$|\s)|~{3,}|sent from my\b)", line, re.IGNORECASE):
            break
        if not line or re.match(
            r"^(?:[>:|#*={<>;]|\[\[(?:file|image|category):)", line, re.IGNORECASE
        ):
            continue
        keep.append(
            re.sub(
                r"\[\[user(?: talk)?:.*$|\d\d:\d\d,\s+\d{1,2}\s+\w+\s+\d{4}.*$",
                "",
                line,
                flags=re.IGNORECASE,
            )
        )
    return " ".join(keep)


def line_check():
    for text, n, k in [
        ("> quote.\nFour words\nright here\n-- name", 4, 4),
        ("First one.\nLine two?", 4, 2),
        ("Long\n" + "word " * 19, 20, 20),
        ("Why this?\n> quote\nYes!\n~~~", 3, 2),
    ]:
        assert first.opening(text)[0] == n
        assert first.opening(joined(text))[:2] == (n, k)
    assert first.opening("Long\n" + "word " * 19)[1] == 1


def prevalence(pairs, j):
    pos = sum(any(rec[j] for rec in q) for q in pairs.values())
    neg = sum(any(not rec[j] for rec in q) for q in pairs.values())
    if 0 < pos < 11 or 0 < neg < 11:
        return None
    return float(np.mean([rec[j] for q in pairs.values() for rec in q]))


def lines(w, root, check, loader, parent):
    line_check()
    path = w / "cards/TP185-bind/result.json"
    assert (
        lane.pin(path) == parent["mapping"] == first.MAPPING
        and lane.pin(tempo.__file__) == parent["splitter"]
    )
    groups = lane.read(path)["groups"]
    bind = first.bound(root / "results", "TP243-bind")
    result = {}
    for tag, source in zip(["first", "second"], loader(w), strict=True):
        assert Counter(r[1] for r in source) == bind[tag]["labels"]
        rows, op, pairs = defaultdict(list), defaultdict(list), defaultdict(list)
        for i, (key, y, t) in enumerate(source):
            if not i % 200:
                check()
            label = y if tag == "first" else groups[y]["feeling"]
            if label not in first.HIGH | first.REF:
                continue
            prev = first.opening(t)
            txt = joined(t)
            after = first.opening(txt)
            assert (prev is None) == (after is None)
            if prev is None:
                continue
            assert prev[0] == after[0]
            rows[key].append((label, tempo.measure(txt)))
            if prev[0] >= 20:
                pairs[key].append((prev[1] < 20, after[1] < 20))
                op[key].append((label, [float(after[1] < 20), min(20, after[1])]))
        both = {
            k: pairs[k]
            for k, v in op.items()
            if {l in first.HIGH for l, _ in v} == {True, False}
        }
        a = first.event_table(op, "TP243-opening", "joined-" + tag, check)
        assert len(both) == a["writers"] == parent["table"][tag]["writers"]
        assert (
            sum(map(len, both.values()))
            == a["reports"]
            == parent["table"][tag]["reports"]
        )
        tab = {
            "priorRate": prevalence(both, 0),
            "joinedRate": prevalence(both, 1),
            "opening": a,
        }
        for j, measure in enumerate(["words", "slope"]):
            check()
            tab[measure] = event.compare(
                rows,
                j,
                first.HIGH,
                first.REF,
                np.random.default_rng(seed("TP243-lines" + tag + measure)),
            )
        result[tag] = tab
    return {
        "table": result,
        "splitter": parent["splitter"],
        "mapping": parent["mapping"],
    }


def sensitivity(w, root, name, check, loader):
    assert lane.pin(Path("docs/exchange/r43/dec21a/SENSITIVITY_2026-12-22.md")) == RULE
    trade_arm = name == "TP241-incentives"
    src = "TP241-ask" if trade_arm else "TP243-opening"
    path = root / "results" / (src + ".json")
    assert lane.pin(path) == PARENTS[src]
    parent = lane.read(path)["result"]
    assert parent["rule"] == first.RULE and "closed" not in parent
    assert lane.pin(root / "results/TP241-243-check.json") == parent["controlPin"]
    check()
    res = (
        negotiation(root, check, parent)
        if trade_arm
        else lines(w, root, check, loader, parent)
    )
    return {**res, "rule": RULE, "parent": PARENTS[src]}


if __name__ == "__main__":
    negotiation_check()
    line_check()
    print(
        "Seat reversal, positive and null deviations, wrapped and punctuated openings passed."
    )
