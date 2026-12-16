"""TP120. Keep author parity, calibration and the fitted topic labels fixed across all comparisons."""

import gzip
import hashlib
import json
import os

import numpy as np
import word_table_lane as lane
from day_need import CHANGE, NEEDS as ALL_NEEDS, validate
from rapid_gpu import require_pin
from rapid_nulls import heads
from w39_anxiety_loss import outside_tags
from w39_key_events import intercept
from w39_leg40 import write
from w39_leg40_gpu import ORDER_PIN, Q45_PIN

NEEDS = ("competence", "respect", "belonging", "body")
CALL = "own_slopes_beat_stranger_slopes"
POINT = "own_slopes_minus_stranger_slopes"


def roster(week, binding, check, signed_ids=None, signed_marks=None):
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
            marks = []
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
                if signed_marks is not None:
                    marks.append((list(ALL_NEEDS).index(a["need"]), list(CHANGE).index(a["change"])) if a else (-1,-1))
            counts["authors"] += 1
            qualified = sum(c >= 0 for c in codes) >= 100
            if sum(c != -2 for c in codes) < 100:
                continue
            counts["signedRoster"] += qualified
            counts["validRoster"] += 1
            for local, (identifier, code) in enumerate(zip(ids, codes, strict=True)):
                if signed_ids is not None and qualified and code != -2:
                    signed_ids.append(identifier)
                    if signed_marks is not None:
                        signed_marks.append(marks[local])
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


def panel(week, check, signed_ids=None, signed_marks=None):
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
    data, counts, agreement = roster(week, binding, check, signed_ids, signed_marks)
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


def first_timing(week, signed_ids, check):
    job = week / "jobs/Q58"
    proof = lane.read(job / "roster-prefix.json")
    manifest = lane.read(week / "jobs/Q57/filler-order.json")
    require_pin(week / "jobs/Q57" / manifest["file"], manifest["pin"])
    with gzip.open(week / "jobs/Q57" / manifest["file"], "rt", encoding="utf8") as src:
        order = json.load(src)
    if manifest["source"] != Q45_PIN or len(signed_ids) != manifest["first"] or signed_ids != order[:manifest["first"]] or proof["rows"] != len(signed_ids):
        raise ValueError("Q58 signed roster and original Q45 membership differ")
    arm = job / "B-r40_timing"
    require_pin(arm / "protocol.json", proof["protocolPin"])
    digest = hashlib.sha256()
    byte_count = 0
    values = []
    coding = {"ahead": 1, "landed": -1, "neither": 0}
    with (arm / "rows.jsonl").open("rb") as src:
        for i, key in enumerate(signed_ids):
            if i % 2048 == 0:
                check()
            line = src.readline()
            row = json.loads(line)
            if row["index"] != i or row["id"] != key or row["binding"] != proof["protocolPin"]:
                raise ValueError("Q58 signed row differs from the original opening")
            digest.update(line)
            byte_count += len(line)
            v = row["values"]
            if v is not None and set(v) != {"timing"}:
                raise ValueError("Q58 timing schema differs")
            values.append(np.nan if v is None else coding[v["timing"]])
    if (digest.hexdigest(), byte_count, int(np.isfinite(values).sum())) != (proof["prefixPin"], proof["prefixBytes"], proof["valid"]):
        raise ValueError("Q58 complete signed prefix differs")
    return np.array(values), proof


def agreement_filter(codes, b_marks, timing, both):
    if codes.shape != (len(timing), 3) or b_marks.shape != (len(timing), 2):
        raise ValueError("Reader rosters differ")
    paired = (codes[:, :2] == b_marks).all(axis=1) & (codes[:, :2] >= 0).all(axis=1)
    same_time = (codes[:, 2] >= 0) & (codes[:, 2] - 1 == timing)
    return paired & np.isfinite(timing) & (same_time if both else True)


def heldout_rotation_point(op, y, design, writers, halves, topics, *, writer_gains=False):
    """The registered own-minus-stranger skill, independent of repeat reliability."""
    y = np.asarray(y, dtype=float)
    if not (np.isfinite(y).all() and np.isfinite(design).all()):
        raise ValueError("Rotation point requires finite retained inputs")
    ids, person = np.unique(writers, return_inverse=True)
    z = np.column_stack((np.ones(len(y)), design))
    strata = np.unique(topics, return_inverse=True)[1] if topics is not None else None
    fits, train, test = [], [], []
    for h in (0, 1):
        select = halves == h
        adjusted = y
        if strata is not None:
            offsets = op._strata_effects(y, design, person, len(ids), strata, int(strata.max())+1, select)
            adjusted = y - offsets[strata]
        train.append(op._stats(z, adjusted, person, len(ids), select))
        test.append(op._stats(z, adjusted, person, len(ids), ~select))
        fits.append(op._fit(train[h], z.shape[1], "pooled"))
    repeat = np.flatnonzero(fits[0][2] & fits[1][2])
    if len(repeat) < 3:
        return None
    cycle = np.random.default_rng([23, 40]).permutation(len(repeat))
    other = np.empty_like(cycle)
    other[cycle] = np.roll(cycle, -1)
    totals, own_errors, stranger_errors = [], [], []
    for fit, tr, te in zip(fits, train, test, strict=True):
        totals.append(te["yty"][repeat] - te["ysum"][repeat]**2 / te["n"][repeat])
        pooled = op._pool(*fit[:3])[0][repeat]
        mean_y = tr["ysum"][repeat] / tr["n"][repeat]
        mean_x = tr["ZtZ"][repeat, 0, 1:] / tr["n"][repeat, None]
        for coef, errors in ((pooled, own_errors), (pooled[other], stranger_errors)):
            own_level = coef.copy()
            own_level[:, 0] = mean_y - np.einsum("ij,ij->i", own_level[:, 1:], mean_x)
            errors.append(op._sse(own_level, te, repeat))
    totals = np.asarray(totals)
    usable = (totals > 1e-12 * np.maximum(1., np.abs(totals).max())).all(axis=0)
    if usable.sum() < 3:
        return None
    if writer_gains:
        gain = (np.asarray(stranger_errors) - np.asarray(own_errors))[:, usable]
        return ids[repeat[usable]], (gain / totals[:, usable]).mean(axis=0)
    def skill(errors):
        return (1 - np.asarray(errors)[:, usable] / totals[:, usable]).mean(axis=0).mean()
    return float(skill(own_errors) - skill(stranger_errors))


def singular_repeat(error, op):
    frame = error.__traceback__
    while frame.tb_next:
        frame = frame.tb_next
    return frame.tb_frame.f_code is op._sb.__code__ and frame.tb_frame.f_locals.get("r") == -1


def measure(week, unit, check):
    import op_person_slopes as op

    observed_name = unit.removesuffix("-rotated")
    matched = observed_name in ("TP120-timing-agreed-need", "TP120-timing-agreed-all")
    if not matched and unit not in ("TP120-first", "TP120-rotated", "TP120-timing-B", "TP120-timing-B-rotated"):
        raise ValueError("Unknown slopes unit")
    rotate = unit.endswith("rotated")
    prior = week / "cards/TP120-first"
    timing = unit.startswith("TP120-timing-")
    observed = week / "cards" / observed_name if timing else prior
    if rotate and not (observed / "result.json").is_file():
        raise ValueError("Apply the band only after the registered observed fits")
    signed_ids = [] if timing else None
    signed_marks = [] if matched else None
    x, w, labels, data, counts, agreement = panel(week, check, signed_ids, signed_marks)
    extra, proof = first_timing(week, signed_ids, check) if timing else (None, None)
    agreement_scope = {}
    if matched:
        folder = week / "leg40/inputs/TP120-reader-roster"
        manifest = lane.read(folder/"result.json")
        require_pin(folder/"codes.npy", manifest["codesPin"])
        if manifest["orderedPin"] != hashlib.sha256("\n".join(signed_ids).encode()).hexdigest() or manifest["levels"] != [list(ALL_NEEDS), list(CHANGE), ["landed","neither","ahead"]] or manifest["missing"] != -1:
            raise ValueError("W labels or opening order differ")
        codes = np.load(folder/"codes.npy", allow_pickle=False)
        keep = agreement_filter(codes, np.asarray(signed_marks), extra, observed_name.endswith("-all"))
        extra = np.where(keep, extra, np.nan)
        agreement_scope = {"filter": observed_name, "kept": int(keep.sum()), "wRosterPin": lane.pin(folder/"result.json")}
    idx, people, half, event, core, valid = data
    checked = (counts["signedRoster"], counts["validRoster"]) == (388, 852)
    dest = week / "cards" / unit
    if matched and rotate:
        checkpoint = lane.read(week / "leg40/inputs/TP120-block29-rotation-checkpoints.json")["units"][unit]
        require_pin(observed / "result.json", checkpoint["observedPin"])
        for relative, digest in checkpoint["files"].items():
            require_pin(dest / relative, digest)
    tables = {}
    for name, mask in (("signed", core), ("valid", np.ones_like(core))):
        if (rotate or timing) and name == "valid":
            continue
        topics = derive_topics(x, idx[mask], prior / name, check)
        ok = mask & valid
        design = np.zeros((ok.sum(), 8))
        codes = event[ok]
        marked = np.flatnonzero(codes >= 0)
        design[marked, codes[marked]] = np.where(codes[marked] < 4, 1, -1)
        strata = topics[valid[mask]]
        if timing:
            keep = np.isfinite(extra)
            selected = np.flatnonzero(ok)
            if len(selected) != len(extra):
                raise ValueError("Q58 timing and selected matrix differ")
            if matched:
                retained_people = people[selected[keep]]
                signed_counts = np.bincount(people[selected[keep]][event[selected[keep]] >= 0], minlength=people.max()+1)
                agreement_scope.update(writers=int(len(np.unique(retained_people))), writersStillAt100Signed=int((signed_counts >= 100).sum()))
            ok[selected[~keep]] = False
            design = np.column_stack((design[keep], extra[keep]))
            strata = strata[keep]
        verified_point = set()
        if matched and rotate:
            # Verify the alternate calculation on two already-saved controls. No reader is run.
            control_scores = (x @ heads(w, "TP120", "rot", 0).T)[idx[ok]]
            for code, groups in (("plain", None), ("topics", strata)):
                file = dest / name / "rotation-000" / (labels[0] + "-" + code + ".json")
                if file.is_file():
                    want = lane.read(file)
                    got = heldout_rotation_point(op, control_scores[:, 0], design, people[ok], half[ok], groups)
                    if want is None or got is None or not np.isclose(want, got, atol=1e-12, rtol=0):
                        raise ValueError("Independent held-out point differs from the saved control")
                    verified_point.add(code)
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
                    try:
                        r = op.run(scores[:, j], design, people[ok], half[ok],
                                   strata=groups, B=200 if rotate else 2000, seed=23)
                    except ZeroDivisionError as exc:
                        if not (matched and rotate and code in verified_point and singular_repeat(exc, op)):
                            raise
                        point = heldout_rotation_point(op, scores[:, j], design, people[ok], half[ok], groups)
                        write(folder / (ch + "-" + code + ".recovery.json"),
                              {"cause": "undefined repeat correction at r=-1", "heldoutPoint": point})
                        write(file, point)
                        continue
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
                    if matched:
                        tables[key]["undefinedRepeatRecoveries"] = len(list((dest / name).glob("rotation-*/" + ch + "-" + code + ".recovery.json")))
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
            **({"timingPrefix": proof, "observedParentPin": lane.pin(prior / "result.json"),
                "timingCoding": {"ahead": 1, "landed": -1, "neither": 0},
                "controlScope": "Signed roster, B timing and B need. Missing timing is excluded. Reader W agreement and timing are separate restrictions."} if timing else {}),
            **({"readerAgreement": agreement_scope, "controlScope": "Original signed-roster writers restricted to openings meeting the named reader agreement."} if matched else {}),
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
