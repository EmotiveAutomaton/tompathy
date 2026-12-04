"""TP127 D1 language and D2 post-award readings, computed on the source host."""

import bisect
import gzip
import json
import os
from collections import defaultdict

import numpy as np
import week_spark as fit
import word_table_lane as lane
from rapid_gpu import require_pin
from scipy.special import expit
from w39_cards import CHANNELS
from w39_frozen import Q21, REG
from w39_leg40 import write
from w39_leg40_arguments import matched_fit, roster_ids, scores
from w39_leg40_awards import RECIPIENT, blind, ident
from w39_leg40_sources import RELEASES, STAGE, manifest


def followups(files, sample, check):
    winners = {r["sourceId"]: r for r in sample if r["award"] == 1}
    authors = {r["author"] for r in winners.values()}
    op = {
        k: ident(v["op-userID"])
        for k, v in lane.read(files["conversations.json"]).items()
    }
    reply = {}
    notices = []
    exposure = defaultdict(list)
    candidates = defaultdict(list)
    with files["utterances.jsonl"].open(encoding="utf8") as stream:
        for i, line in enumerate(stream):
            if i % 2048 == 0:
                check()
            row = json.loads(line)
            ts = row["timestamp"]
            if type(ts) not in (int, float) or ts <= 0:
                continue
            who = ident(row["user"])
            parent, root = row["reply-to"], row["root"]
            if (
                parent in winners
                and who is not None
                and who == op[root]
                and root == winners[parent]["conversation"]
            ):
                reply[row["id"]] = (parent, ts)
            if who == "deltabot":
                matches = {
                    v.casefold() for v in RECIPIENT.findall(row.get("text") or "")
                }
                if len(matches) == 1:
                    notices.append((parent, root, matches.pop(), ts))
            elif who in authors and parent is not None:
                exposure[who].append(ts)
                text = blind(row.get("text"), who)
                if text:
                    candidates[who].append((ts, row["id"], text))
    confirmations = defaultdict(list)
    for parent, root, recipient, ts in notices:
        if parent in reply:
            key, giver_ts = reply[parent]
            r = winners[key]
            if (
                recipient == r["author"]
                and root == r["conversation"]
                and r["at"] <= giver_ts <= ts
            ):
                confirmations[key].append(ts)
    if set(confirmations) != set(winners):
        raise ValueError("Original positive award confirmations do not reproduce")
    for times in exposure.values():
        times.sort()
    for items in candidates.values():
        items.sort(key=lambda v: (v[0], v[1]))
    result = {}
    coverage = defaultdict(int)
    for key, row in winners.items():
        who = row["author"]
        denom = bisect.bisect_left(exposure[who], row["at"])
        items = candidates[who]
        after = bisect.bisect_right(items, min(confirmations[key]), key=lambda v: v[0])
        if not denom:
            coverage["zeroEarlierComments"] += 1
        if after == len(items):
            coverage["noEligibleLaterComment"] += 1
        if denom and after < len(items):
            _, follow_id, text = items[after]
            result[row["id"]] = (row["earlier"] / denom, follow_id, text)
    coverage.update(
        awards=len(winners),
        usable=len(result),
        uniqueFollowups=len({v[1] for v in result.values()}),
    )
    return result, dict(coverage)


def projections(week, out, texts, check):
    from day_story_openness import encoder

    registration = fit.ROOT / "registration.json"
    require_pin(registration, REG)
    for key, sha in lane.read(registration)["models"].items():
        if key.startswith("base/") or key == "channels.npz":
            require_pin(fit.MODELS / key, sha)
    q21 = fit.ROOT / "jobs/Q21"
    require_pin(q21 / "receipt.json", Q21)
    require_pin(
        q21 / "pride.npz", lane.read(q21 / "receipt.json")["outputs"]["pride.npz"]
    )
    with np.load(q21 / "pride.npz", allow_pickle=False) as d:
        theta = d["theta"].reshape(-1)
    keys = sorted(texts)
    encode = None
    values = {}
    folder = out / "batches"
    folder.mkdir(parents=True, exist_ok=True)
    for start in range(0, len(keys), 64):
        check()
        batch = keys[start : start + 64]
        p = folder / f"{start:04d}.npz"
        if not p.exists():
            if encode is None:
                encode = encoder(fit.MODELS / "base")
            x = encode([texts[k] for k in batch], check)
            rage = fit.channels(x)[:, CHANNELS.index("RAGE")]
            pride = expit(x @ theta[:-1] + theta[-1])
            tmp = p.with_suffix(".partial")
            with tmp.open("wb") as stream:
                np.savez_compressed(stream, keys=batch, rage=rage, pride=pride)
            os.replace(tmp, p)
        with np.load(p, allow_pickle=False) as d:
            if d["keys"].tolist() != batch:
                raise ValueError("TP127 saved batch order differs")
            a = np.column_stack([d["rage"], d["pride"]])
            if (
                a.shape != (len(batch), 2)
                or not np.isfinite(a).all()
                or np.any((a < 0) | (a > 1))
            ):
                raise ValueError("TP127 frozen scores differ from probability bounds")
            values.update(zip(batch, a.tolist(), strict=True))
        write(out / "progress.json", {"rows": len(values), "total": len(keys)})
    return values


def surprise(data, check):
    # Regress the fixed PRIDE reading on prior rate with the named index control.
    info = {"rows": len(data), "slope": None, "shuffled95": None, "belowBand": None}
    if not data:
        return info
    groups = defaultdict(list)
    for i, entry in enumerate(data):
        groups[entry[0]].append(i)
    rate, control, y = np.array([entry[1:] for entry in data]).T
    movable = [np.array(ix) for ix in groups.values() if np.ptp(rate[ix]) > 0]
    info.update(
        threads=len(groups),
        permutableThreads=len(movable),
        permutableRows=sum(map(len, movable)),
    )
    cov = np.column_stack((np.ones(len(y)), control))

    def residual(array):
        return array - cov @ np.linalg.lstsq(cov, array, rcond=None)[0]

    def slope(x):
        x = residual(x)
        denom = x @ x
        return None if denom < 1e-12 else float(x @ yc / denom)

    yc = residual(y)
    info["slope"] = slope(rate)
    if info["slope"] is not None:
        joint = np.column_stack((cov, rate))
        second = float(np.linalg.lstsq(joint, y, rcond=None)[0][-1])
        info["secondBuildAbsoluteDifference"] = abs(info["slope"] - second)
    if info["slope"] is None or not movable:
        return info
    draws = []
    rng = np.random.default_rng(23)
    for b in range(2000):
        if b % 50 == 0:
            check()
        x = rate.copy()
        for ix in movable:
            x[ix] = rng.permutation(rate[ix])
        value = slope(x)
        if value is None:
            return info
        draws.append(value)
    lo, hi = np.quantile(draws, [0.025, 0.975]).tolist()
    info.update(
        shuffled95=[lo, hi],
        draws=len(draws),
        belowBand=bool(info["slope"] < 0 and info["slope"] < lo),
    )
    return info


def measure(week, check):
    out = week / "cards/TP127-followup"
    inputs = week / "leg40/inputs"
    ids = roster_ids(week)
    primary = week / "cards/TP127-primary/result.json"
    first = lane.read(primary)
    for job in ("Q56", "G32"):
        require_pin(week / "jobs" / job / "done.json", first["pins"][job])
    require_pin(inputs / "tp127-pairs.jsonl.gz", first["pairInfoPin"])
    with gzip.open(inputs / "tp127-pairs.jsonl.gz", "rt", encoding="utf8") as stream:
        sample = list(map(json.loads, stream))
    folder = STAGE / RELEASES["TP127-intake"]
    require_pin(
        folder / "STAGED.json",
        lane.read(week / "cards/TP127-intake/result.json")["markerPin"],
    )
    _, files = manifest(folder, check)
    after, coverage = followups(files, sample, check)
    with gzip.open(inputs / "tp127-blind.jsonl.gz", "rt", encoding="utf8") as stream:
        texts = {"index-" + r["id"]: r["text"] for r in map(json.loads, stream)}
    texts.update({"after-" + key: text for _, key, text in after.values()})
    values = projections(week, out, texts, check)
    pairs = defaultdict(list)
    for r in sample:
        pairs[r["pair"]].append(r)
    panels = {
        role: scores(week, job, ids) for role, job in (("B", "Q56"), ("W", "G32"))
    }
    fits, slopes = {}, {}
    for role in ("B", "W") if first["agreement"]["qualified"] else ("length",):
        design, threads, data = [], [], []
        for both in pairs.values():
            win, lose = sorted(both, key=lambda r: -r["award"])

            def control(row, role=role):
                return (
                    row["words"] / 100 if role == "length" else panels[role][row["id"]]
                )

            if role == "length" or all(
                p[r["id"]] is not None for p in panels.values() for r in both
            ):
                design.append(
                    [
                        win["earlier"] - lose["earlier"],
                        control(win) - control(lose),
                        values["index-" + win["id"]][0]
                        - values["index-" + lose["id"]][0],
                    ]
                )
                threads.append(win["conversation"])
            if win["id"] in after and (
                role == "length"
                or all(p[win["id"]] is not None for p in panels.values())
            ):
                rate, key, _ = after[win["id"]]
                data.append(
                    (win["conversation"], rate, control(win), values["after-" + key][1])
                )
        fits[role] = matched_fit(design, threads, check, columns=3)
        slopes[role] = surprise(data, check)
    write(
        out / "result.json",
        {
            "card": "TP127-followup",
            "primaryPin": lane.pin(primary),
            "registration": REG,
            "prideReceiptPin": Q21,
            "coverage": coverage,
            "rageFits": fits,
            "surprise": slopes,
            "pairedDistances": "The two matched commenters have one symmetric distance in needs and one cosine likeness per pair. Each has zero within-pair contrast, so their coefficients in the registered conditional fit are unidentified.",
            "scope": "D2 uses the first eligible comment in this release by the same writer strictly after the first verified award confirmation. Prior rate divides earlier visible confirmations by earlier dated, attributable non-root comments. Permutations exchange prior rates only among awarded observations within their original thread.",
            "limit": "These are frozen language readings and one poster's award. A null, an unidentifiable comparison or an immovable shuffle cannot establish a community response.",
        },
    )
    return 0
