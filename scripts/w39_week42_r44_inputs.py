"""Bound inputs for December 15. Save only non-identifying summaries in results."""
import csv
import json
from collections import Counter

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_r44_bind import EVENTS, digest, frozen


def agreement(a, b):
    ok = np.isfinite(a) & np.isfinite(b)
    if ok.sum() < 3 or min(np.ptp(a[ok]), np.ptp(b[ok])) == 0:
        raise ValueError("Not enough variation to identify agreement")
    return float(np.corrcoef(a[ok], b[ok])[0, 1]), int(ok.sum())


def shares(r23, writer_mean):
    # Under independent errors, corr(mean2, mean3) = sqrt(rel2 * rel3).
    # A negative correspondence supplies no positive same-construct reliability.
    from scipy.optimize import brentq

    def reliability(rho, n):
        return n * rho / (1 + (n - 1) * rho)

    if not 0 < r23 <= 1:
        return 0., None
    onlooker = brentq(lambda r: reliability(r, 2) * reliability(r, 3) - r23**2, 0., 1.)
    return onlooker, min(1., max(0., writer_mean)**2 / reliability(onlooker, 5))


def onlookers(week, check):
    import pandas as pd
    from w39_event import RATINGS
    from rapid_head_check import HEAD

    path = week / "copies/events.npz"
    require_pin(path, EVENTS)
    parent = week / "cards/TP176-bind/result.json"
    raw = week.parent / "readers/data/crowd-enVent2023/corpus/crowd-enVent_validation.tsv"
    require_pin(raw, lane.read(parent)["sourcePins"][raw.name])
    cols = ["text_id", "prolific_id"]
    frame = pd.read_csv(raw, sep="\t", quoting=csv.QUOTE_NONE, dtype=str, usecols=cols + RATINGS,
                        keep_default_na=False)
    if (frame.duplicated(cols).any() or len(frame) != 6000 or frame[cols].eq("").any().any()
            or not frame.groupby("text_id").size().eq(5).all()):
        raise ValueError("Expected five distinct onlookers for every release ID")
    frame["rank"] = [digest("TP176:split:" + i + ":" + j) for i, j in frame[cols].values]
    frame = frame.sort_values(["text_id", "rank"])
    cube = frame[RATINGS].apply(pd.to_numeric, errors="coerce").to_numpy().reshape(1200, 5, 22)
    keys = [digest("R37:23:envent:" + k) for k in frame.text_id.iloc[::5]]
    with np.load(path, allow_pickle=False) as f:
        index = {k: i for i, k in enumerate(f["id"].tolist())}
        counts = Counter(f["emotion"].tolist())
        if len(index) != 6600 or len(counts) != 13 or len(set(keys)) != 1200:
            raise ValueError("Event roster mismatch")
        hit = [index[x] for x in keys if x in index]
        people = f["writer"]
        n, n2 = len(np.unique(people)), len(np.unique(people[hit]))
        y = f["Y"][hit]
    if n != 2379:
        raise ValueError("Writer roster differs")
    pins = {"source": lane.pin(raw), "events": EVENTS, "TP176": lane.pin(parent)}
    result = dict(feelings=dict(counts), matched=len(hit) == 1200, matches=len(hit),
                  writers=n, panelWriters=n2, pins=pins)
    carry = week / "copies/carry"
    head = week.parent / "week-20261122/TP58-candidate-b/payload/models/tags.npz"
    for f in (carry / "envent-ids.npy", carry / "envent-mark.npz"):
        require_pin(f, lane.read(carry / "manifest.json")["files"][f.name])
        pins[f.name] = lane.pin(f)
    require_pin(head, HEAD)
    pins["needHead"] = HEAD
    ids = np.load(carry / "envent-ids.npy", allow_pickle=False)
    with np.load(carry / "envent-mark.npz", allow_pickle=False) as v, np.load(head, allow_pickle=False) as a:
        result["rotationsRebuildable"] = bool(len(ids) == 6600 and set(ids.tolist()) == index.keys()
                                             and v["x"].shape == (6600, a["weights"].shape[1])
                                             and len(a["weights"]) == len(a["bias"]) == 19)
    if not result["matched"]:
        return result
    summaries = {}
    left, right, mean = [np.nanmean(z, axis=1) for z in (cube[:, :2], cube[:, 2:], cube)]
    for j, name in enumerate(RATINGS):
        check()
        split, ns = agreement(left[:, j], right[:, j])
        cross, nc = agreement(y[:, j], mean[:, j])
        rho, own = shares(split, cross)
        summaries[name] = dict(split=split, splitN=ns, selfMean=cross, selfN=nc, onlooker=rho, writer=own)
    own = [s["writer"] for s in summaries.values() if s["writer"] is not None]
    if len(own) < 12:
        raise ValueError("Too few scales with identifiable reliability")
    result.update(ratings=summaries, identified=len(own), settings=dict(
        PF_NW=n, PF_NE=6600, PF_NW2=n2, PF_NE2=len(hit),
        PF_OREL=float(np.median([s["onlooker"] for s in summaries.values()])),
        PF_RREL=float(np.median(own))))
    return result


def eligible_pairs(finish, back, win, cov):
    ok = np.isfinite(win) & np.isfinite(cov).all((1, 2))
    a, b = (finish == 1) & (back == 0), (finish == 0) & (back == 1)
    left, right = ok & a[:, 0] & b[:, 1], ok & a[:, 1] & b[:, 0]
    return left | right, np.where(left, 1 - win, win)


def list_pairs(week, dest, check):
    from w39_week42_second_votes import load

    finish, back, _, win, cov, _, _, pins = load(week, check)
    mask, ask_won = eligible_pairs(finish, back, win, cov)
    if mask.sum() != 294 or ask_won[mask].sum() != 74:
        raise ValueError("TP179-back winner accounting differs")
    # Keep original source offsets private. The downstream job binds to both the
    # ordered draw and this selection before attaching any clarity code.
    file = dest / "contrasts.json"
    frozen(file, json.dumps([[int(i), int(ask_won[i])] for i in np.flatnonzero(mask)]).encode())
    return dict(sourcePins=pins, contrasts=int(mask.sum()), askingWins=int(ask_won[mask].sum()),
                privatePin=lane.pin(file), host="spark")


def quartiles(chars, win, cov, lengths, finish, seed):
    voted = np.isfinite(win)
    cuts = np.quantile(chars[voted], [.25, .50, .75])
    complete = voted & np.isfinite(cov).all((1, 2)) & np.isfinite(finish).all(1)
    pair = complete & (finish[:, 0] != finish[:, 1]) & (lengths > 0).all(1)
    delta = np.abs(np.diff(np.log(np.where(lengths > 0, lengths, 1)), axis=1)[:, 0])
    pair &= delta < .10
    won = np.where(finish[:, 0] == 1, win, 1 - win)
    q = np.searchsorted(cuts, chars, side="left")
    rng = np.random.default_rng(seed)
    rows, boots = [], []
    for i in range(4):
        take = pair & (q == i)
        n = int(take.sum())
        if not n:
            raise ValueError("No usable length contrasts in a quarter")
        hits = int(won[take].sum())
        # For a binary share, drawing n rows with replacement has exactly this law.
        draws = rng.binomial(n, hits/n, size=2000) / n
        rows.append(dict(pairs=n, finishWins=hits, share=hits/n,
                         interval=np.quantile(draws, [.025, .975]).tolist()))
        boots.append(draws)
    return dict(voted=int(voted.sum()), emptyRequests=int((voted & (chars == 0)).sum()),
                cuts=cuts.tolist(), contrasts=int(pair.sum()), quarters=rows,
                shortLessLong=rows[0]["share"] - rows[3]["share"],
                interval=np.quantile(boots[0]-boots[3], [.025, .975]).tolist())


def length(week, check):
    from scipy.stats import binomtest
    from w39_week42_votes import observed, outcomes
    from w39_week42_second_votes import load
    from w39_week41_battles import ARENA, MARKER, sequence

    def chars(rows):
        # Answers and requests can themselves contain the literal turn delimiter.
        # Use the original JSON array on the same hash-bound host instead.
        positions = {r["id"]: i for i, r in enumerate(rows)}
        if len(positions) != 20000:
            raise ValueError("Repeated request IDs")
        require_pin(ARENA / "STAGED.json", MARKER)
        require_pin(ARENA / "train.csv", src["sourceTablePin"])
        sizes = np.full(len(positions), -1, dtype=int)
        with (ARENA / "train.csv").open(encoding="utf-8-sig", newline="") as stream:
            for j, row in enumerate(csv.DictReader(stream)):
                if j % 1024 == 0:
                    check()
                i = positions.get(digest("R41:TP146:41:" + row["id"]))
                if i is not None:
                    turns = sequence(row["prompt"])
                    if sizes[i] != -1:
                        raise ValueError("Duplicate battle")
                    sizes[i] = len(turns[0]) if turns else 0
        if (sizes < 0).any():
            raise ValueError("Missing request position")
        return sizes

    rows, finish, _, src, pins1 = observed(week, 20000)
    win, cov, lengths = outcomes(rows, src, check)
    first = quartiles(chars(rows), win, cov, lengths, finish, 0)
    del rows
    check()
    finish, _, _, win, cov, lengths, _, pins2 = load(week, check)
    root = week / "week42/inputs/arena-second"
    require_pin(root / "blind.jsonl", lane.read(root / "source.json")["payloadPin"])
    with (root / "blind.jsonl").open(encoding="utf8") as f:
        second = quartiles(chars(json.loads(line) for line in f), win, cov, lengths, finish, 1)
    if [first["contrasts"], second["contrasts"]] != [437, 483]:
        raise ValueError("Mismatch with fixed TP162/179 winner sets")
    pooled = []
    for a, b in zip(first["quarters"], second["quarters"], strict=True):
        n, k = a["pairs"] + b["pairs"], a["finishWins"] + b["finishWins"]
        ci = binomtest(k, n).proportion_ci(.95, method="exact")
        pooled.append(dict(pairs=n, finishWins=k, share=k/n, interval=list(map(float, ci))))
    return dict(first=first, second=second, pooled=pooled, firstPins=pins1, secondPins=pins2,
                pooledDifference=pooled[0]["share"] - pooled[-1]["share"],
                host="spark", method="First request characters among winners in each draw. Ties at cuts go to the lower quarter. Empty serializations count as zero. Fixed quarters, 2000 within-quarter battle resamples. Exact pooled binomial intervals.")
