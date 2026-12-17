"""TP199-count. Construct in place from Q61 and its bound original Q33 channels."""
import hashlib
import json
import time
import zipfile
from pathlib import Path

import numpy as np

SHEET16 = "a50a050b904209d184f48943ed2e12e95e44ab83513db664b8aa591beb623c8c"
TALK_BIND = "efc5a67ddb79343262d98592c4a391cbad85767c0b9aa7f9bdd82bdfc0c0f191"
CENSUS = "3c99a2f92e51ac48824d83239b87ee0bf4113d9ba5e7de2ee0a0947af907c0e3"
CHANNELS16 = ("SEEKING", "PLAY", "LUST", "CARE", "SADNESS", "RAGE", "FEAR", "DISGUST", "SHAME", "PRIDE")
BAD16 = CHANNELS16[4:9]


def edges16(parent, sender, room, blank, held, high):
    incoming = np.flatnonzero((parent >= 0) & held)
    prior = parent[incoming]
    keep = ((room[incoming] == room[prior]) & (sender[incoming] != sender[prior])
            & ~blank[incoming] & ~blank[prior])
    incoming, prior = incoming[keep], prior[keep]
    grand = parent[prior]
    back = (grand >= 0) & (sender[incoming] == sender[grand.clip(min=0)])
    answered = np.zeros(len(parent), bool)
    rage = answered.copy()
    answered[prior[back]] = True
    rage[prior[back & high[incoming]]] = True
    return incoming, prior, answered[incoming], rage[incoming]


def cap16(person):
    counts = {}
    keep = []
    for i in np.random.default_rng(0).permutation(len(person)):
        p = person[i]
        if counts.get(p, 0) < 30:
            keep.append(i)
            counts[p] = counts.get(p, 0) + 1
    return np.sort(np.array(keep, dtype=int))


def talk_count(w, dest, check):
    import word_table_lane as lane
    from day_archive_jobs import AREA, FILES, WIKI, opaque
    from rapid_gpu import require_pin
    from scipy.stats import spearmanr
    from scipy.special import expit
    from w39_standing_inputs import Q33_RECEIPT
    from w39_talk_order import SALT_PIN
    from w39_week41_gpu import talk_reader_key
    from w39_week42_lead import answer_panel, FEATURES
    from w39_leg40_gpu import hash_ids
    from w39_week42_blocks import writer_halves

    previous = w / "week42/interrupt-20261216/TP199-bind.json"
    require_pin(previous, TALK_BIND)
    bound = lane.read(previous)["result"]
    pins = bound["pins"]
    day = w.parent / "day-20261128"
    archive = AREA / WIKI
    require_pin(archive, FILES[WIKI])
    salt = day / "archive/Q33-private-salt"
    require_pin(salt, SALT_PIN)
    secret = salt.read_bytes()
    base = day / "archive-b/jobs/Q33"
    job = w / "jobs/Q61"
    require_pin(base / "receipt.json", Q33_RECEIPT)
    require_pin(job / "done.json", pins["Q61"])
    old, new = lane.read(base / "receipt.json"), lane.read(job / "done.json")
    if (new["sourceReceiptPin"] != Q33_RECEIPT or not new["originalTagsReproduced"]
            or not new["originalBaseAndTagsReused"]):
        raise ValueError("Q61 is no longer bound to the original base")
    a, ep = answer_panel(w, "Q80", 58960)
    b, rp = answer_panel(w, "Q81", 131408)
    ratings = a | b
    roster = w / "week42/rosters/talk-full.json"
    require_pin(roster, pins["roster"])
    if (ep != pins["Q80"] or rp != pins["Q81"] or len(ratings) != 190368
            or hash_ids(ratings) != lane.read(roster)["orderPin"]):
        raise ValueError("Appraisal binding changed")
    field = FEATURES.index("unpleasantness")
    census = day / "TP79-directed-a/census.json"
    require_pin(census, CENSUS)
    m = lane.read(census)
    week = w.parent / "week-20261122"
    model = week / "models/channels.npz"
    require_pin(model, m["head"])
    with np.load(model, allow_pickle=False) as z:
        active, params, constants = z["active"], z["parameters"], z["constants"]
    cfg = day / "archive-b/spark.json"
    require_pin(cfg, old["owner"]["registration"])
    pride = week / "jobs/Q21/pride.npz"
    require_pin(pride, lane.read(cfg)["pridePin"])
    with np.load(pride, allow_pickle=False) as z:
        theta = z["theta"].reshape(-1)
    ids, prev, rooms, people, blank, flags, lengths, unpleasant, batches = ([] for _ in range(9))
    residual = 0.
    with zipfile.ZipFile(archive) as z, z.open("wiki-corpus/utterances.jsonl") as stream:
        for file, pin in sorted(new["batches"].items()):
            if len(ids) % 2000 == 0:
                check()
            if file != f"from-{len(ids):06d}.npz":
                raise ValueError("Gap in Q61 rows")
            orig, supplement = base / "frozen" / file, job / "batches" / file
            require_pin(orig, old["artifacts"]["frozen/" + file])
            require_pin(supplement, pin)
            with np.load(orig, allow_pickle=False) as ref, np.load(supplement, allow_pickle=False) as q:
                keys = ref["id"].tolist()
                if q["id"].tolist() != keys or q["needX"].shape != (len(keys), 384):
                    raise ValueError("Mismatched Q61 roster")
                x = ref["x"].astype(float)
                # Q61 reused Q33's base and ten. Never apply a base head to the tag encoder.
                rebuilt = np.tile(constants, (len(keys), 1))
                rebuilt[:, active] = expit(x @ params[:-1] + params[-1])
                ten = np.column_stack((rebuilt, expit(x @ theta[:-1] + theta[-1])))
                if ten.shape != (len(keys), 10) or not np.isfinite(ten).all():
                    raise ValueError("Invalid channel reconstruction")
                gap = float(np.max(np.abs(ref["ten"] - ten)))
                if not np.isfinite(gap) or gap > 1e-5:
                    raise ValueError("Saved ten and original base disagree")
                residual = max(residual, gap)
                batches.append(ref["ten"])
                prev.extend(ref["reply"].tolist())
                rooms.extend(ref["conversation"].tolist())
                people.extend(ref["speaker"].tolist())
                flags.extend(ref["admin"].tolist())
                blank.extend(ref["blank"].tolist())
            for key in keys:
                raw = json.loads(next(stream))
                if opaque(secret, "message", raw["id"]) != key:
                    raise ValueError("Archive order changed")
                ids.append(key)
                lengths.append(len(raw["text"].split()))
                row = ratings.get(talk_reader_key(raw["id"]))
                unpleasant.append(row[field] if row is not None and row[field] is not None else np.nan)
        if next(stream, None) is not None or len(set(ids)) != len(ids) or len(ids) != 391294:
            raise ValueError("Message census differs")
    check()
    index = {name: i for i, name in enumerate(ids)}
    parent = np.asarray([index[x] if x else -1 for x in prev])
    ordered = sorted(set(rooms), key=lambda k: hashlib.sha256(("TP79:23:" + k).encode()).digest())
    held_keys = set(ordered[len(ordered)//2:])
    held = np.asarray([key in held_keys for key in rooms])
    ten = np.concatenate(batches)
    logit = np.log(ten[:, 5]) - np.log1p(-ten[:, 5])
    high = logit > m["threshold"]
    if (not np.isfinite(logit).all() or int(high[~held].sum()) != m["calibrationHigh"]
            or int(high[held].sum()) != m["heldHigh"]):
        raise ValueError("TP79 calibration rank did not reproduce")
    inc, prior, answer, rage = edges16(parent, np.asarray(people), np.asarray(rooms),
                                       np.asarray(blank, bool), held, high)
    rating = np.array(unpleasant)[inc]
    if (len(inc), int(answer.sum()), int(np.isfinite(rating).sum())) != (
            bound["edges"], bound["answers"], bound["appraisals"]):
        raise ValueError("TP199 binding counts differ")
    who = np.array(people)[prior]
    take = cap16(who)
    speaker, group, sizes = np.unique(who[take], return_inverse=True, return_counts=True)
    if sizes.max() > 30:
        raise ValueError("Too many edges for one addressee")
    yes = np.bincount(group, weights=answer[take])
    mixed = (yes > 0) & (yes < sizes)
    x = ten[inc[take]]
    u = rating[take]
    ok = np.isfinite(u)
    constant = [k for j, k in enumerate(CHANNELS16) if not np.ptp(x[:, j])]
    correlations = {}
    for j, k in enumerate(CHANNELS16):
        if k in BAD16:
            correlations[k] = (float(spearmanr(x[ok, j], u[ok]).statistic)
                               if np.ptp(x[ok, j]) and np.ptp(u[ok]) else None)
    eligible = [k for k, r in correlations.items() if r is not None and r > 0]
    halves = writer_halves(speaker.tolist())
    words = np.array(lengths)[inc[take]]
    if min(words) < 1:
        raise ValueError("Blank message survived")
    file = dest / "capped.npz"
    tmp = dest / "capped.tmp"
    with tmp.open("xb") as out:
        np.savez_compressed(out, group=group, half=halves[group], size=sizes, ten=x, y=answer[take],
                            rage=rage[take], length=np.log(words), admin=np.array(flags)[inc[take]])
    tmp.replace(file)
    return dict(rawEdges=len(inc), cappedEdges=len(take), addressees=len(sizes),
                mixedAddressees=int(mixed.sum()), mixedEdges=int(sizes[mixed].sum()),
                pairedUnpleasantness=int(ok.sum()), constant=constant, rank=correlations,
                eligible=eligible, opened=bool(mixed.sum() >= 2000 and len(eligible) >= 2),
                channelSource="Q61 reuses Q33. Rebuilt all ten on the original base and verified the saved scores.",
                maxError=residual, panelPin=lane.pin(file), bindingPin=TALK_BIND, thresholdPin=CENSUS,
                headPins=[m["head"], lane.pin(pride)])

