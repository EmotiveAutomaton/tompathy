"""TP120. Keep author parity, calibration and the fitted topic labels fixed across all comparisons."""

import gzip
import json
import os

import numpy as np
import word_table_lane as lane
from day_need import validate
from rapid_gpu import require_pin
from rapid_nulls import heads
from w39_anxiety_loss import outside_tags
from w39_key_events import intercept
from w39_leg40 import write
from w39_leg40_gpu import ORDER_PIN, Q45_PIN

NEEDS = ("competence", "respect", "belonging", "body")
CALL = "own_slopes_beat_stranger_slopes"
POINT = "own_slopes_minus_stranger_slopes"


def roster(week, binding, check):
    order = week / "copies/blog-order.json"
    require_pin(order, ORDER_PIN)
    meta = lane.read(order)
    groups = order.parent / meta["file"]
    require_pin(groups, meta["pin"])
    b = week / "jobs/Q45"
    require_pin(b / "done.json", Q45_PIN)
    require_pin(b / "rows.jsonl", lane.read(b / "done.json")["rowsPin"])
    w = week / "jobs/G24"
    wdone = lane.read(w / "done.json")
    require_pin(w / "rows.jsonl", wdone["rowsPin"])
    with (w / "rows.jsonl").open(encoding="utf8") as stream:
        prefix = list(map(json.loads, stream))
    if len(prefix) != 30000 or len(prefix) != wdone["rows"]:
        raise ValueError("G24 prefix length differs")
    agreement = {"valid": 0, "sameNeed": 0, "sameChange": 0, "sameBoth": 0}
    people, halves, event, core, valid, indices = [], [], [], [], [], []
    counts = {"authors": 0, "openings": 0, "signedRoster": 0, "validRoster": 0}
    with (
        gzip.open(groups, "rt", encoding="utf8") as authors,
        (b / "rows.jsonl").open(encoding="utf8") as src,
    ):
        responses = map(json.loads, src)
        for person, ids in enumerate(map(json.loads, authors)):
            if person % 64 == 0:
                check()
            codes = []
            for identifier in ids:
                answer = next(responses)
                if answer["id"] != identifier:
                    raise ValueError("Q45 opening order differs")
                a = answer["values"]["B-need"]
                if a is not None and validate(a) is None:
                    raise ValueError("Invalid Q45 mark")
                pos = counts["openings"]
                counts["openings"] += 1
                if pos < len(prefix):
                    row = prefix[pos]
                    if row["id"] != identifier:
                        raise ValueError("G24 prefix differs")
                    v = row["values"]["W-need"]
                    if v is not None and a is not None:
                        same = a["need"] == v["need"], a["change"] == v["change"]
                        agreement["valid"] += 1
                        agreement["sameNeed"] += same[0]
                        agreement["sameChange"] += same[1]
                        agreement["sameBoth"] += all(same)
                code = -2 if a is None else -1
                if a and a["need"] in NEEDS and a["change"] in ("gain", "loss"):
                    code = NEEDS.index(a["need"]) + 4 * (a["change"] == "loss")
                codes.append(code)
            counts["authors"] += 1
            qualified = sum(c >= 0 for c in codes) >= 100
            if sum(c != -2 for c in codes) < 100:
                continue
            counts["signedRoster"] += qualified
            counts["validRoster"] += 1
            for local, (identifier, code) in enumerate(zip(ids, codes, strict=True)):
                indices.append(binding[identifier])
                people.append(person)
                halves.append(local % 2)
                event.append(code)
                core.append(qualified)
                valid.append(code != -2)
        if next(responses, None) is not None or len(indices) != len(binding):
            raise ValueError("Q45 or Q57 extra openings")
    agreement["prefix"] = len(prefix)
    return (
        tuple(np.array(x) for x in (indices, people, halves, event, core, valid)),
        counts,
        agreement,
    )


def panel(week, check):
    root = week / "jobs/Q57"
    meta = lane.read(root / "done.json")
    require_pin(root / "opening-keys.json", meta["orderPin"])
    openings = lane.read(root / "opening-keys.json")
    where = {}
    vectors, probabilities = [], []
    for file, sha in sorted(meta["batches"].items()):
        check()
        path = root / "batches" / file
        require_pin(path, sha)
        with np.load(path, allow_pickle=False) as f:
            keys = f["id"].tolist()
            for key in keys:
                if key in where:
                    raise ValueError("Repeated content key")
                where[key] = len(where)
            vectors.append(f["x"])
            probabilities.append(f["ten"])
    x = np.concatenate(vectors)
    ten = np.concatenate(probabilities)
    binding = {i: where[k] for i, k in openings}
    if len(binding) != meta["rows"] or len(where) != meta["uniqueTexts"]:
        raise ValueError("Q57 opening or distinct text count differs")
    folder = week / "copies/carry"
    carry = lane.read(folder / "manifest.json")
    ed = folder / "ed-mark.npz"
    require_pin(ed, carry["files"][ed.name])
    labels = carry["source"]["panels"]["ed"]["channels"]
    with np.load(ed, allow_pickle=False) as f:
        weights = f["channels"]
        outside = outside_tags(weights, f["tags"])
    if len(labels) != ten.shape[1] or len(labels) != len(weights):
        raise ValueError("Opening channel count differs")
    for weight, prob in zip(weights, ten.T, strict=True):
        check()
        intercept(x, weight, prob)
    data, counts, agreement = roster(week, binding, check)
    return x, outside, labels, data, counts, agreement


def derive_topics(x, indices, src, check):
    import op_topics

    path = src / "topics.npy"
    if not path.is_file():
        check()
        _, labels, _ = op_topics._kmeans(x[indices], 16, np.random.default_rng(40), 50)
        path.parent.mkdir(exist_ok=True, parents=True)
        tmp = path.with_suffix(".partial")
        with tmp.open("wb") as f:
            np.save(f, np.asarray(labels, dtype=np.int32), allow_pickle=False)
        os.replace(tmp, path)
    labels = np.load(path, allow_pickle=False)
    if len(labels) != len(indices) or np.any((labels < 0) | (labels >= 16)):
        raise ValueError("Saved topic label array differs from this roster")
    return labels


def measure(week, unit, check):
    import op_person_slopes as op

    if unit not in ("TP120-first", "TP120-rotated"):
        raise ValueError("Unknown slopes unit")
    rotate = unit.endswith("rotated")
    prior = week / "cards/TP120-first"
    if rotate and not (prior / "result.json").is_file():
        raise ValueError("Apply the band only after the registered observed fits")
    x, w, labels, data, counts, agreement = panel(week, check)
    idx, people, half, event, core, valid = data
    checked = (counts["signedRoster"], counts["validRoster"]) == (388, 852)
    dest = week / "cards" / unit
    tables = {}
    for name, mask in (("signed", core), ("valid", np.ones_like(core))):
        if rotate and name == "valid":
            continue
        topics = derive_topics(x, idx[mask], prior / name, check)
        ok = mask & valid
        design = np.zeros((ok.sum(), 8))
        codes = event[ok]
        marked = np.flatnonzero(codes >= 0)
        design[marked, codes[marked]] = np.where(codes[marked] < 4, 1, -1)
        strata = topics[valid[mask]]
        for i in range(200 if rotate else 1):
            folder = dest / name / (f"rotation-{i:03}" if rotate else "cells")
            pending = any(
                not (folder / (ch + "-" + k + ".json")).is_file()
                for ch in labels
                for k in ("plain", "topics")
            )
            if not pending:
                continue
            check()
            scores = (x @ (heads(w, "TP120", "rot", i) if rotate else w).T)[idx[ok]]
            for j, ch in enumerate(labels):
                for code, groups in (("plain", None), ("topics", strata)):
                    check()
                    file = folder / (ch + "-" + code + ".json")
                    if file.is_file():
                        continue
                    r = op.run(
                        scores[:, j],
                        design,
                        people[ok],
                        half[ok],
                        strata=groups,
                        B=200 if rotate else 2000,
                        seed=23,
                    )
                    if rotate:
                        observation = r["heldout"][POINT]["d"]
                    else:
                        r.pop("people")
                        observation = {"result": r}
                        if name == "signed":
                            observation["ownSlopes"] = op.verdict(r, None, CALL)[
                                "verdict"
                            ]
                            observation["pooledVsGroup"] = op.verdict(
                                r, None, "pooled_slopes_beat_group"
                            )["verdict"]
                    write(file, observation)
            write(
                dest / "progress.json",
                {
                    "roster": name,
                    "rotations": i + 1 if rotate else 0,
                    "channels": len(labels),
                },
            )
        for ch in labels:
            for code in ("plain", "topics"):
                key = f"{name}/{ch}/{code}"
                if rotate:
                    v = [
                        lane.read(
                            dest
                            / name
                            / f"rotation-{i:03}"
                            / (ch + "-" + code + ".json")
                        )
                        for i in range(200)
                    ]
                    real = [a for a in v if a is not None]
                    tables[key] = {
                        "finite": len(real),
                        "band": np.percentile(real, [2.5, 97.5]).tolist()
                        if len(real) == 200
                        else None,
                    }
                else:
                    tables[key] = lane.read(
                        dest / name / "cells" / (ch + "-" + code + ".json")
                    )
    write(
        dest / "result.json",
        {
            "card": unit,
            "counts": counts,
            "control": checked,
            "g24": agreement,
            "tables": tables,
            "calibration": {
                "minimumSigned": 100,
                "registeredAuthors": 388,
                "descriptiveAuthors": 852,
                "maximumOpenings": 200,
            },
            "limit": "At most 200 openings per writer. A repeatable relationship with a channel reading can also reflect writing style.",
        },
    )
    return 0
