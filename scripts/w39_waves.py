"""Registered person-wave comparisons from the released ratings and saved Q37 rows."""

import numpy as np
from scipy.special import expit
from scipy.stats import spearmanr

import week_spark as fit
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_nulls import heads
from w39_cards import CHANNELS
from w39_frozen import REG
from w39_rosters import staged
from w39_source import SCALES, WAVES

NAMES = ("FEAR", "SADNESS", "RAGE", "DISGUST", "PLAY", "worry")
PAIRS = (("FEAR", "fear"), ("SADNESS", "sadness"), ("RAGE", "anger"),
         ("worry", "worry"), ("DISGUST", "disgust"), ("PLAY", "happiness"),
         ("FEAR", "anxiety"), ("SADNESS", "anxiety"))


def frozen(week, source, keys, check, *, job="Q37", original_pin=None):
    rows = staged(week, source)
    folder = week / "jobs" / job / source
    receipt = lane.read(folder / "done.json")
    if original_pin is not None and receipt.get("originalReceiptPin") != original_pin:
        raise ValueError("The supplemental vectors belong to different original scores")
    if receipt["registration"] != REG or receipt["source"] != source or receipt["rows"] != len(rows):
        raise ValueError("Q37 and source roster differ")
    parts = {key: [] for key in keys}
    offset = 0
    for name, digest in sorted(receipt["batches"].items()):
        check()
        file = folder / "batches" / name
        require_pin(file, digest)
        with np.load(file, allow_pickle=False) as data:
            size = len(data["id"])
            if data["id"].tolist() != [r["id"] for r in rows[offset:offset + size]]:
                raise ValueError("Frozen IDs differ from the source order")
            for key in keys:
                values = data[key]
                if len(values) != size or not np.isfinite(values).all():
                    raise ValueError("Nonfinite or incomplete frozen readings")
                parts[key].append(values)
        offset += size
    if offset != len(rows):
        raise ValueError("Incomplete Q37 roster")
    return rows, {k: np.concatenate(v) for k, v in parts.items()}


def per_text(rows, data):
    records = [(i, r) for i, r in enumerate(rows) if r["kind"] in ("long", "short")]
    people, who = np.unique([r["writer"] for _, r in records], return_inverse=True)
    wave = np.asarray([int(r["wave"]) - 1 for _, r in records])
    kind = np.asarray([int(r["kind"] == "short") for _, r in records])
    if not np.isin(wave, (0, 1, 2)).all() or len(set(zip(who, wave, kind))) != len(records):
        raise ValueError("Repeated or invalid person-wave-text cell")
    def rating(value):
        try:
            score = float(value)
        except (ValueError, TypeError):
            return np.nan
        return score if score in range(1, 10) else np.nan
    y = np.array([[rating(r["measures"][k]) for k in SCALES] for _, r in records])
    ix = np.array([i for i, _ in records])
    obs = np.column_stack([data["ten"][ix, CHANNELS.index(k)] for k in NAMES[:-1]] +
                          [data["worry"][ix].reshape(-1)])
    return people, (who, wave, kind), y, obs, data["x"][ix]


def two_text_mean(a, axis):
    n = np.isfinite(a).sum(axis=axis)
    return np.divide(np.nansum(a, axis=axis), n, where=n > 0, out=np.full(n.shape, np.nan))


def structure(n, index, ratings, outputs):
    shape = (n, 3, 2)
    y = np.full(shape + (len(SCALES),), np.nan)
    y[index] = ratings
    both = np.isfinite(y[:, :, 0]) & np.isfinite(y[:, :, 1])
    if np.any(y[:, :, 0][both] != y[:, :, 1][both]):
        raise ValueError("Long and short texts disagree about the same rating")
    a = np.full(shape + (len(NAMES),), np.nan)
    a[index] = outputs
    return a, two_text_mean(y, 2)


def rotations(week, n, index, x, obs, check):
    require_pin(fit.ROOT / "registration.json", REG)
    file = fit.MODELS / "channels.npz"
    require_pin(file, lane.read(fit.ROOT / "registration.json")["models"]["channels.npz"])
    with np.load(file, allow_pickle=False) as h:
        active = np.arange(9)[h["active"]].tolist()
        ix = [active.index(CHANNELS.index(k)) for k in NAMES[:-1]]
        weights = h["parameters"][:-1, ix].T
        bias = h["parameters"][-1, ix]
    if not np.allclose(expit(x @ weights.T + bias), obs[:, :-1], atol=1e-5, rtol=1e-5):
        raise ValueError("Q37 fixed channels did not reproduce")
    out = np.full((200, n, 3, 2, len(ix)), np.nan)
    for j in range(200):
        check()
        out[j][index] = expit(x @ heads(weights, "TP94", "rot", j).T + bias)
    return out


def cross_section(a, y, rot, check):
    import op_own_cross as op
    n = len(y)
    means = two_text_mean(a, 2).reshape(n * 3, -1)
    bands = two_text_mean(rot, 3).reshape(len(rot), n * 3, -1)
    who = np.arange(n).repeat(3)
    waves = np.tile(np.eye(3)[:, 1:], (n, 1))
    tables = {}
    for group, names, scales in (
        ("bad", NAMES[:4], SCALES[:6]),
        ("good", ("PLAY",), ("happiness", "relaxation")),
        ("worryScalar", ("worry",), SCALES[:6]),
    ):
        check()
        cols = [NAMES.index(k) for k in names]
        pairs = [(names.index(k), scales.index(s)) for k, s in PAIRS if k in names and s in scales]
        r = op.run(means[:, cols], y.reshape(n*3, -1)[:, [SCALES.index(k) for k in scales]],
                   pairs, who, R_rot=None if group == "worryScalar" else bands[:, :, cols],
                   covariates=waves, B=2000, seed=23)
        tables[group] = dict(readings=names, ratings=scales, result=r,
                             verdicts={names[i]+"/"+scales[j]:op.verdict(r,(i,j),"above") for i,j in pairs})
    return tables


def measure(week, name, check):
    import op_waves as op
    if name == "TP94h":
        import json
        import op_own_cross as own
        rows, data = frozen(week, WAVES, ("ten",), check)
        events = [(i,r) for i,r in enumerate(rows) if r["kind"] == "event"]
        folder = week / "jobs/Q41" / WAVES
        proof = lane.read(folder / "done.json")
        require_pin(folder / "rows.jsonl", proof["rowsPin"])
        ratings, vectors, feature, writers = [], [], [], []
        with (folder / "rows.jsonl").open(encoding="utf8") as stream:
            for (i,r),rec in zip(events,map(json.loads,stream),strict=True):
                if r["id"] != rec["id"]:
                    raise ValueError("Life-event feature roster differs")
                value = rec["values"]["B-features"]
                keys=list(lane.core.FEATURES)
                feature.append(np.nan if value is None else value[keys.index("pleasantness")]-value[keys.index("unpleasantness")])
                vectors.append(data["ten"][i,CHANNELS.index("PLAY")]-data["ten"][i,CHANNELS.index("SADNESS")])
                try:
                    impact=float(r["impact"])
                except (TypeError,ValueError):
                    impact=np.nan
                if np.isfinite(impact) and not -10<=impact<=10:
                    raise ValueError("Impact outside released scale")
                ratings.append(impact)
                writers.append(r["writer"])
        result=own.run(np.column_stack((feature,vectors)),np.array(ratings)[:,None],
                       [(0,0),(1,0)],np.array(writers),B=2000,seed=23)
        return dict(card=name,counts=dict(events=len(events),writers=len(set(writers)),validImpact=int(np.isfinite(ratings).sum())),
                    control=dict(orderedSourceAndFeaturesMatch=True),tables=dict(result=result,order=["B pleasantness less unpleasantness","PLAY less SADNESS"]),
                    limit="Impact and text describe the same reported life event. This is a descriptive comparison.")
    rows, data = frozen(week, WAVES, ("x","worry","ten"), check)
    people, index, per_rating, per_reading, x = per_text(rows, data)
    if len(people) != 1152 or not all(r["complete"] for r in rows if r["kind"] in ("long","short")):
        raise ValueError("Complete before-language panel differs")
    a, y = structure(len(people), index, per_rating, per_reading)
    m = two_text_mean(a, 2)
    happy, sad = y[..., SCALES.index("happiness")], y[..., SCALES.index("sadness")]
    control = dict(happinessSadness=float(spearmanr(happy.ravel(), sad.ravel(), nan_policy="omit").statistic),
                   playMinusSadness=float(spearmanr((m[...,4]-m[...,1]).ravel(),(happy-sad).ravel(),nan_policy="omit").statistic))
    if not (control["happinessSadness"] < 0 < control["playMinusSadness"]):
        raise ValueError("TP94 person-wave positive control failed")
    rot = rotations(week, len(people), index, x, per_reading, check)
    counts = dict(writers=len(people), texts=len(x), long=int((index[2]==0).sum()), short=int(index[2].sum()),
                  missingTexts=int(len(people)*6-len(x)), missingRatings=dict(zip(SCALES,(~np.isfinite(y)).sum((0,1)).tolist())))
    if name == "TP94a":
        tables = cross_section(a, y, rot, check)
    elif name == "TP94bcde":
        tables = {}
        for scalar in (False, True):
            names = ("worry",) if scalar else NAMES[:-1]
            pairs = [(names.index(k), SCALES.index(s)) for k,s in PAIRS if k in names]
            for rel in (.6,.8):
                check()
                r = op.run(a[..., -1:] if scalar else a[..., :-1], y, pairs, reading_rot=None if scalar else rot,
                           rel_rating=rel, B=2000, seed=23)
                tables[("scalar" if scalar else "channels")+f"/reliability-{rel}"] = dict(readings=names,ratings=SCALES,
                    result=r, verdicts={names[i]+"/"+SCALES[j]:dict(change=op.verdict(r,(i,j),"change","above"),
                    lagInChanges=op.verdict(r,(i,j),"lagged_diff_eiv","inside",m=.1)) for i,j in pairs})
    else:
        raise ValueError("Unregistered wave comparison")
    return dict(card=name,counts=counts,control=control,tables=tables,
                sourcePins=dict(roster=lane.pin(week/"sources"/(WAVES+".json")),frozen=lane.pin(week/"jobs/Q37"/WAVES/"done.json")),
                limit="Pandemic prompts and single-item ratings accompany the same writing. Within-person change and lagged change are distinct from cross-sectional agreement.")
