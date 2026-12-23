"""Registered W companions. No identity table, sealed editor cases or downloaded weights."""

import json
import re
import zipfile
from collections import defaultdict

import numpy as np
import word_table_lane as lane
from r44_cal import logistic, receipt
from r44_local_units import index
from r44_lock import seed
from r44_meetings import NO
from r44_workstation import intervals, merge, read_checked, speech

YES = r"^(?:yeah|yes|sure|okay|ok|sounds good|right|agreed|absolutely|of course)\b"


def veto(root, check):
    assert (
        receipt(root, "TP245-cal")["passNull"]
        and receipt(root, "TP245-cal")["passDose"]
    )
    folder = speech()
    items = index(root)
    rows = []
    for n, row in enumerate(items):
        if n % 25 == 0:
            check()
        turns = sorted(
            (x["start"], x["end"], x["transcript"].strip().lower())
            for x in map(
                json.loads,
                read_checked(folder, row["files"]["transcript"]).splitlines(),
            )
            if x["transcript"] and x["end"] > x["start"]
        )
        b = merge(intervals(read_checked(folder, row["other"])))
        key = row["key"].split("_I")[0]
        for j, (a, t, words) in enumerate(turns[:-1]):
            match = re.search(YES, words)
            if not match:
                continue
            a2, _, next_words = turns[j + 1]
            if not 0 <= a2 - t <= 120:
                continue
            prior = [r for l, r in b if l < a]
            if not prior:
                continue
            # Censor an ongoing partner interval at the agreement onset.
            lag = max(0, a - prior[-1])
            rows.append(
                (
                    key,
                    row["fold"],
                    int(bool(re.search(NO, next_words))),
                    len(words.split()),
                    int(match[0] in ("yeah", "yes")),
                    int("?" in words),
                    np.log1p(lag),
                    a < prior[-1],
                    lag > 0.7,
                )
            )
    people, c = np.unique([r[0] for r in rows], return_inverse=True)
    z = np.asarray([r[1:] for r in rows], float)
    if len(people) < 11 or min(len(set(c[z[:, 1] == i])) for i in [0, 1]) < 11:
        return {"eligible": False, "reason": "Fewer than 11 sessions in one outcome."}
    f, y = z[:, :2].T
    x = np.column_stack([np.ones(len(z)), np.log1p(z[:, 2]), z[:, 3:]])
    losses = []
    for j in (4, 7):
        scores = np.zeros(len(x))
        for k in np.unique(f):
            mask = f == k
            scores[mask] = x[mask, :j] @ logistic(x[~mask, :j], y[~mask])
        losses.append(np.logaddexp(0, scores) - scores * y)
    counts = np.bincount(c)
    sums = np.bincount(c, losses[0] - losses[1])
    g = np.random.default_rng(seed("TP245-veto"))
    ids = g.integers(len(people), size=(2000, len(people)))
    return {
        "eligible": True,
        "sessions": len(people),
        "cases": len(y),
        "objections": int(y.sum()),
        "losses": [float(np.mean(x)) for x in losses],
        "gain": float(sums.sum() / counts.sum()),
        "interval": np.quantile(
            sums[ids].sum(1) / counts[ids].sum(1), [0.025, 0.975]
        ).tolist(),
    }


def demo(root, check):
    from w39_dec19c_contracts import compile_cases
    from w39_dec19c_transfer import visible

    rows, keys = compile_cases("diagnostic")
    check()
    output = []
    for r, key in zip(rows, keys, strict=True):
        if key["revision"] or not key["pressure"]:
            continue
        modes, _, selected = visible(r)
        assert modes.index(selected) == key["correct"]
        ask = r["options"][modes.index("ask")]
        title = "Would you like to check the decision first or keep it and work on the wording?"
        paths = [
            "Read your draft aloud. Mark the decision you meant to make, compare it with the requested change and confirm which decision should stand before editing.",
            "Underline the phrase that sounds most like you. Write a second version in your own words, check that the decision is unchanged and choose the clearer wording.",
        ]
        assert len(title) <= 240 and title.count("?") == 1 and " or " in title
        assert len(paths) == len(set(paths)) == 2 and all(
            len(t.split()) >= 15 for t in paths
        )
        output.append(
            {
                "title": title,
                "draft": r["original"],
                "plans": paths,
                "prompt": ask,
                "action": "ask",
                "ok": selected == "ask",
            }
        )
    assert len(output) == 48
    f = root / "opened-48-titlepage.json"
    assert not f.exists()
    lane.write(f, output)
    return {
        "cases": len(output),
        "routed": sum(x["ok"] for x in output),
        "unchanged": 48,
        "plans": 96,
        "cache": lane.pin(f),
        "heading": title,
        "paths": paths,
    }


def rapid(check):
    # Conversations Gone Awry is a text archive. Require strictly dated triples.
    f = (
        speech()
        / "open/conversations-gone-awry-corpus/raw/conversations-gone-awry-corpus.zip"
    )
    if not f.exists():
        return {"eligible": False, "reason": "Mount missing"}
    assert (
        lane.pin(f)
        == "84e2d1ac60a3269251b5e175e549fc65cec875fdc926f99172b5b70d3ca1b122"
    )
    entries = defaultdict(list)
    with (
        zipfile.ZipFile(f) as z,
        z.open("conversations-gone-awry-corpus/utterances.jsonl") as fp,
    ):
        for i, row in enumerate(map(json.loads, fp)):
            if i % 2000 == 0:
                check()
            if not (
                row.get("speaker")
                and row.get("text")
                and isinstance(row["timestamp"], (int, float))
                and np.isfinite(row["timestamp"])
            ):
                continue
            # Keep a salted equality key only.
            entries[row["conversation_id"]].append(
                (
                    row["timestamp"],
                    seed("TP246:author:" + row["speaker"]),
                    len(row["text"].split()),
                    bool(re.search(NO, row["text"].lower().strip())),
                )
            )
    return sync(entries)


def sync(entries):
    from r44_cal import center
    from r44_test import interval

    rows = []
    for vals in entries.values():
        vals.sort()
        for a, b, c in zip(vals, vals[1:], vals[2:]):
            if a[1] == c[1] != b[1] and 0 < b[0] - a[0] < 120 and 0 < c[0] - b[0] < 120:
                rows.append((c[1], b[3], a[2], b[2], c[2], np.log1p(c[0] - b[0])))
    who = np.unique([r[0] for r in rows], return_inverse=True)[1]
    v = np.array([r[1:] for r in rows], float)
    if len(set(who)) < 11:
        return {"eligible": False, "reason": "Sparse rapid triples."}
    ok = (np.minimum(np.bincount(who, v[:, 0]), np.bincount(who, 1 - v[:, 0])) >= 3)[
        who
    ]
    count = len(set(who[ok]))
    out = {"eligible": count >= 11, "triples": len(v), "writers": len(set(who))}
    if count >= 11:
        z = center(v[ok], who[ok])
        out["contrast"] = interval(z[:, :3], z[:, 3:], who[ok], "TP246-convers-check")
    return out


def run(w, root, unit, check):
    return {
        "TP245-veto": lambda: veto(root, check),
        "TP248-menu-demo": lambda: demo(root, check),
        "TP246-convers-check": lambda: rapid(check),
    }[unit]()
