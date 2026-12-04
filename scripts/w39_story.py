"""Original Q30 story means with Q37s worry. Match and verify every durable sentence."""

import csv

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_nulls import heads
from scipy.special import expit
from w39_cards import CHANNELS
from w39_rosters import stories


def panel(week, check, *, include_sentence_scores=False):
    from day_archive_jobs import AREA, STORIES
    from w39_frozen import Q21, REG
    from week_spark import MODELS, ROOT

    full, parts, folder, original = stories(week)
    q = week / "jobs/Q37s"
    receipt = lane.read(q / "done.json")
    if receipt["storyRows"] != len(full):
        raise ValueError("Q37s story count differs")
    worry = []
    for path in sorted((q / "batches").glob("from-*.npz")):
        require_pin(path, receipt["batches"][path.name])
        with np.load(path, allow_pickle=False) as d:
            start = len(worry)
            count = min(len(d["id"]), len(full) - start)
            if list(d["id"][:count]) != [r["id"] for r in full[start : start + count]]:
                raise ValueError("Story/worry alignment differs")
            worry.extend(d["worry"][:count].reshape(-1))
        if len(worry) == len(full):
            break
    values = []
    vectors = []
    offset = 0
    for path in sorted((folder / "frozen").glob("from-*.npz")):
        check()
        require_pin(path, original["artifacts"]["frozen/" + path.name])
        with np.load(path, allow_pickle=False) as d:
            n = len(d["id"])
            if list(d["id"]) != [r["id"] for r in parts[offset : offset + n]]:
                raise ValueError("Story/frozen alignment differs")
            values.append(d["ten"])
            vectors.append(d["x"])
            offset += n
    if offset != len(parts):
        raise ValueError("Incomplete Q30 frozen parts")
    require_pin(ROOT / "registration.json", REG)
    require_pin(
        MODELS / "channels.npz",
        lane.read(ROOT / "registration.json")["models"]["channels.npz"],
    )
    with np.load(MODELS / "channels.npz", allow_pickle=False) as f:
        active = f["active"].astype(int)
        if list(active) != list(range(9)):
            raise ValueError("Story channel support differs")
        w, b = f["parameters"][:-1].T, f["parameters"][-1]
    pf = ROOT / "jobs/Q21"
    require_pin(pf / "receipt.json", Q21)
    require_pin(
        pf / "pride.npz", lane.read(pf / "receipt.json")["outputs"]["pride.npz"]
    )
    with np.load(pf / "pride.npz", allow_pickle=False) as f:
        pride = f["theta"].ravel()
    w = np.vstack((w, pride[:-1]))
    b = np.r_[b, pride[-1]]
    x = np.vstack(vectors)
    y = np.vstack(values)
    if np.max(np.abs(expit(x[:1000].astype(float) @ w.T + b) - y[:1000])) > 1e-5:
        raise ValueError("Frozen ten-head positive control failed")
    n = np.array([r["n"] for r in full])
    starts = np.cumsum(n) - n
    avg = lambda z: np.add.reduceat(z, starts, axis=0) / n[:, None]
    nums = lambda v: (
        float(v) if v and v.strip().lower() not in ("nan", "na", "null") else np.nan
    )
    with (AREA / STORIES).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        keys = ["stressful", "importance", "draining", "frequency"]
        columns = reader.fieldnames
        rdata = [[nums(row.get(k)) for k in keys] for row in reader]
    result = full, np.array(rdata), keys, columns, np.array(worry), avg(y), x, w, b, avg
    return (*result, y) if include_sentence_scores else result


def measure(week, check):
    import op_own_cross as own

    full, y, labels, cols, worry, r, x, w, b, avg = panel(week, check)
    writers = np.array([s["writer"] for s in full])
    present = [
        i for i, key in enumerate(labels) if key in cols and np.isfinite(y[:, i]).any()
    ]
    if 0 not in present:
        return {
            "counts": {"stories": len(full), "columns": present},
            "control": {"frozenHeadsVerified": True},
            "verdict": "stressful unavailable",
        }
    rot = np.empty((200, len(full), 10))
    for i in range(200):
        check()
        rot[i] = avg(expit(x @ heads(w, "TP104", "rot", i).T + b))
    pairs = [(CHANNELS.index("FEAR"), present.index(0))]
    res = own.run(r, y[:, present], pairs, writers, R_rot=rot, B=2000, seed=23)
    wd = own.run(
        worry[:, None], y[:, present], [(0, present.index(0))], writers, B=2000, seed=23
    )
    tables = {
        "channel": res,
        "worry": wd,
        "channelVerdict": own.verdict(res, pairs[0], "above"),
        "worryVerdict": own.verdict(wd, (0, present.index(0)), "above"),
    }
    if set(range(4)) <= set(present):
        sad = CHANNELS.index("SADNESS")
        tables["sadnessFrequency"] = own.run(
            r,
            y[:, [3, 2]],
            [(sad, 0)],
            writers,
            R_rot=rot,
            covariates=y[:, [0, 1]],
            B=2000,
            seed=23,
        )
    return {
        "counts": {
            "stories": len(full),
            "writers": len(set(writers)),
            "missing": np.isnan(y).sum(0).tolist(),
        },
        "control": {"reproducedOriginalFrozenHead": True},
        "ratingOrder": [labels[i] for i in present],
        "tables": tables,
        "limit": "The writer recalled the event after it happened. Associations between her ratings and story scores do not identify the order of feelings during the event.",
    }
