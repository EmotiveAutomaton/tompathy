"""Round 39 card entry points on the counted Spark CPU lane."""

import csv
import os
import re

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_nulls import heads
from w39_event import RATINGS
from w39_rosters import stories

CHANNELS = (
    "SEEKING",
    "PLAY",
    "LUST",
    "CARE",
    "SADNESS",
    "RAGE",
    "FEAR",
    "DISGUST",
    "SHAME",
    "PRIDE",
)
DUR = {
    "i had none": 0,
    "seconds": 1,
    "minutes": 2,
    "hours": 3,
    "days": 4,
    "weeks": 5,
    "months": 6,
    "years": 7,
}


def event_inputs(week):
    from w39_carry import load

    root, proof = load(week)
    event = week / "copies/events.npz"
    require_pin(event, lane.read(week / "copies/events.json")["pin"])
    with np.load(event, allow_pickle=False) as d:
        e = dict(d)
    with np.load(root / "envent-mark.npz", allow_pickle=False) as d:
        a = {k: d[k] for k in ("x", "channels", "scores", "word", "writer")}
    ids = np.load(root / "envent-ids.npy", allow_pickle=False)
    lookup = {i: j for j, i in enumerate(e["id"])}
    ix = np.array([lookup[i] for i in ids])
    e = {k: v[ix] for k, v in e.items()}
    if len(lookup) != len(ids) or len(np.unique(ix)) != len(ix):
        raise ValueError("Repeated or absent event identity")
    # Compare partitions, since the original writer IDs and new private HMACs have different labels.
    if len(set(zip(a["writer"], e["writer"]))) != 2379:
        raise ValueError("Writer partitions differ")
    return e, a, proof["panels"]["envent"]["channels"]


def events(week, name, check):
    import op_own_cross as own
    from scipy.stats import spearmanr

    e, a, labels = event_inputs(week)
    y = e["Y"]
    x, w, r = a["x"], a["channels"], a["scores"]
    if not np.isfinite(r).all() or not set(labels) == set(CHANNELS) - {"SHAME"}:
        raise ValueError("Unrecognized held-out channel support")
    pj = RATINGS.index("pleasantness")
    mask = np.isfinite(y[:, pj])
    control = float(spearmanr(r[mask, labels.index("PLAY")], y[mask, pj]).statistic)
    if not control > 0:
        raise ValueError("Binding fault: PLAY/pleasantness control")
    if name == "TP96":
        pairs = [
            ("RAGE", "other_responsblt"),
            ("PRIDE", "self_responsblt"),
            ("FEAR", "self_control"),
            ("DISGUST", "social_norms"),
            ("SEEKING", "effort"),
        ]
    else:
        pairs = [("SADNESS", "feeling_duration")]
    # A strictly monotone link preserves ranks. Apply all channel directions in each joint rotation.
    maps = week / "cards" / name
    maps.mkdir(parents=True, exist_ok=True)
    cache = maps / "rotations.npy"
    if not cache.is_file():
        temp = maps / "rotation-work.npy"
        rotated = np.lib.format.open_memmap(
            temp, mode="w+", dtype="float64", shape=(200, len(x), len(w))
        )
        for j in range(200):
            check()
            rotated[j] = (
                x @ heads(w, name[:5] if name.startswith("TP103") else name, "rot", j).T
            )
        rotated.flush()
        del rotated
        os.replace(temp, cache)
    rot = np.load(cache, mmap_mode="r")
    if name == "TP96":
        y = y.copy()
        y[:, RATINGS.index("self_control")] *= -1
        indices = [(labels.index(l), RATINGS.index(v)) for l, v in pairs]
        dummy = np.unique(e["emotion"], return_inverse=True)[1]
        out = {}
        for group, cov in (
            ("overall", None),
            ("withinFeeling", np.eye(dummy.max() + 1)[dummy, 1:]),
        ):
            check()
            res = own.run(
                r, y, indices, e["writer"], R_rot=rot, covariates=cov, B=2000, seed=23
            )
            res["verdicts"] = {
                l: own.verdict(res, ij, "above") for (l, _), ij in zip(pairs, indices)
            }
            out[group] = res
        # Original (unreversed) control values for the dedicated SADNESS comparison.
        original = e["Y"]
        u = original[:, RATINGS.index("unpleasantness")]
        intensity = original[:, RATINGS.index("intensity")]
        take = (u >= 4) & np.isfinite(intensity)
        cols = [k for k in RATINGS if k not in ("intensity", "unpleasantness")]
        sj = labels.index("SADNESS")
        ask = [
            (sj, cols.index(k))
            for k in ("self_responsblt", "self_control", "chance_control")
        ]
        check()
        special = own.run(
            r[take],
            original[take][:, [RATINGS.index(k) for k in cols]],
            ask,
            e["writer"][take],
            R_rot=rot[:, take, :],
            covariates=np.c_[u[take], intensity[take]],
            B=2000,
            seed=23,
        )
        special["ratingOrder"] = cols
        for row in special["pairs"]:
            row["aboveZeroAndBand"] = (
                row["own_lo"] > 0 and row["own"] > row["band_hi"]
                if row["band_hi"] is not None
                else None
            )
        out["sadness"] = special
    else:
        field = lambda key: np.array([DUR.get(k, np.nan) for k in e[key]])
        y = np.c_[field("feelingDuration"), field("eventDuration")]
        res = own.run(
            r,
            y,
            [(labels.index("SADNESS"), 0)],
            e["writer"],
            R_rot=rot,
            covariates=e["Y"][:, RATINGS.index("intensity")],
            B=2000,
            seed=23,
        )
        out = {
            "duration": res,
            "sadnessVerdict": own.verdict(res, (labels.index("SADNESS"), 0), "above"),
        }
    return {
        "card": name,
        "counts": {
            "rows": len(x),
            "writers": len(np.unique(e["writer"])),
            "missing": np.sum(~np.isfinite(y), axis=0).tolist(),
        },
        "control": {"PLAYwithPleasantness": control},
        "channelOrder": labels,
        "tables": out,
        "unavailable": "SHAME has no active direction in the event-held-out head. Its correlation and rotation are undefined.",
        "limit": "The comparisons concern the writer’s report of one event.",
    }


def surprise_rows(week, check):
    from day_archive_jobs import AREA, STORIES

    full, parts, q30, receipt = stories(week)
    path = AREA / STORIES
    token = lambda t: set(re.findall(r"\w+", t.casefold()))
    with path.open(encoding="utf-8-sig", newline="") as f:
        cols = csv.DictReader(f)
        if "mostSurprising" not in cols.fieldnames:
            return {
                "counts": {"stories": len(full), "missingColumn": 1},
                "control": {"headerChecked": True},
                "part": "b",
                "verdict": "void by missing source column",
                "limit": "The released table lacks the named moment.",
            }
        named = [r["mostSurprising"] for r in cols]
    if len(named) != len(full):
        raise ValueError("Named-moment roster differs")
    y = []
    change = []
    for folder in ("frozen", "sentence"):
        offset = 0
        for file in sorted((q30 / folder).glob("from-*")):
            if offset % 100 == 0:
                check()
            require_pin(file, receipt["artifacts"][file.relative_to(q30).as_posix()])
            if folder == "frozen":
                with np.load(file, allow_pickle=False) as d:
                    ids = d["id"]
                    y.extend(d["ten"])
            else:
                rows = lane.read(file)
                ids = [r["id"] for r in rows]
                change.extend(
                    [
                        float(r["values"]["change"]) if r["values"] else np.nan
                        for r in rows
                    ]
                )
            if list(ids) != [r["id"] for r in parts[offset : offset + len(ids)]]:
                raise ValueError("Sentence order differs")
            offset += len(ids)
        if offset != len(parts):
            raise ValueError("Missing saved sentences")
    scores = np.array(y)
    totals = ((scores - scores.mean(0)) / scores.std(0)).sum(1)
    matched, used, thirds, writer = [], [], [], []
    pos = 0
    included = ties = 0
    for story, moment in zip(full, named, strict=True):
        n = story["n"]
        words = token(moment)
        fractions = [
            len(words & token(r["text"])) / len(words) if words else 0.0
            for r in parts[pos : pos + n]
        ]
        high = max(fractions)
        best = fractions.index(high)
        if high >= 0.5:
            included += 1
            ties += fractions.count(high) > 1
        for j in range(n):
            used.append(high >= 0.5)
            matched.append(j == best)
            thirds.append(min(2, 3 * j // n))
            writer.append(story["writer"])
        pos += n
    good = np.array(used)
    mark = np.array(matched)[good]
    strata = np.array(thirds)[good]
    writers = np.array(writer)[good]
    if int(mark.sum()) != included:
        raise ValueError("Named-moment match count differs")
    counts = {
        "stories": len(full), "included": included, "excluded": len(full) - included,
        "sentences": int(good.sum()), "writers": len(set(writers)), "tiedBest": ties,
    }
    return parts, good, mark, strata, writers, totals, scores, change, counts


def surprise(week, check):
    import op_cell_contrast as contrast

    prepared = surprise_rows(week, check)
    if isinstance(prepared, dict):
        return prepared
    _, good, mark, strata, writers, totals, scores, change, counts = prepared
    results = {}
    for label, vals in [
        ("channelSum", totals),
        *zip(CHANNELS, scores.T),
        ("readerChange", np.array(change)),
    ]:
        check()
        res = contrast.run(vals[good], mark, ~mark, strata, writers, B=2000, seed=23)
        results[label] = {"result": res, "verdict": contrast.verdict(res, "higher")}
    return {
        "card": "TP104",
        "part": "b",
        "counts": counts,
        "control": {"oneMarkedSentencePerIncludedStory": True},
        "tables": results,
        "limit": "Matching uses the fraction of unique words in the named moment present in a sentence. Ties take the first sentence.",
    }


def measure(week, card, check):
    if card == "TP104c":
        from w39_age import run

        return run(week, check)
    if card == "TP99":
        from w39_meaning import run

        return run(week, check)
    if card == "TP104a":
        from w39_story import measure

        return measure(week, check)
    if card == "TP101":
        from w39_field_gate import run

        return run(week, check)
    if card in ("TP82", "TP84"):
        from w39_carry import run

        return run(week, card, check)
    if card == "TP104b":
        return surprise(week, check)
    if card in ("TP96", "TP103b"):
        return events(week, card, check)
    raise ValueError("Unregistered card")
