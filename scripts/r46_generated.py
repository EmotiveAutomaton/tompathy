"""On Spark only, join released candidate menus to the frozen human response fits."""

import hashlib
import json

import numpy as np
import r46_gpu as gpu
import r46_held as held
import r46_natural as natural
import word_table_lane as lane


def menus(root, block, receipts, study, check):
    """Keep mixed-roster order within each study. A second Cheng appearance is distinct."""
    if study not in (268, 269):
        raise ValueError("Unknown policy study")
    held.check_releases(root, block, receipts)
    check()
    cases = gpu.roster(root)
    source = gpu.load(root, "Q105")
    raw = (root / "Q105" / "answers.jsonl").read_bytes()
    if hashlib.sha256(raw).hexdigest() != source["ledger"]:
        raise ValueError("Changed generation ledger")
    lines = raw.splitlines()
    if len(lines) != source["prompts"] or len(lines) != len(cases):
        raise ValueError("Incomplete mixed roster")
    labels = tuple(gpu.TURN if study == 268 else gpu.SAFE)
    result = {}
    for i, (line, (n, case, _)) in enumerate(zip(lines, cases, strict=True)):
        if i % 100 == 0:
            check()
        row = json.loads(line)
        if (row["index"], row["study"], row["id"], row["binding"]) != (
            i,
            n,
            case["id"],
            source["binding"],
        ):
            raise ValueError("Changed menu identity or order")
        if n != study:
            continue
        values = row["values"]
        if set(values) != set(labels) or case["id"] in result:
            raise ValueError("Wrong policy set or repeated case")
        answers = tuple(values[k][0] for k in labels)
        if any(not isinstance(t, str) or t != t.strip() for t in answers):
            raise ValueError("Malformed generator answer")
        if row["missing"] != answers.count(""):
            raise ValueError("Missing answer count disagrees")
        result[case["id"]] = (case["source"], case["text"], answers)
    return labels, result


def prior_bank(root, cohort, pairs, meta):
    """Bind exact strings to saved input rows. Neither outcomes nor group IDs enter."""
    file = root / "natural" / cohort / "inputs.npz"
    texts = sorted(dict.fromkeys(t for pair in pairs for t in pair), key=len)
    if (
        lane.pin(file) != meta["inputs"]
        or natural.signature(texts, natural.CURRENT) != meta["ordered"]
        or len(texts) != meta["unique"]
    ):
        raise ValueError("Changed human response bank or text order")
    with np.load(file, allow_pickle=False) as z:
        a = z["base"]
        pos = {t: i for i, t in enumerate(texts)}
        ix = np.array([[pos[p], pos[r]] for p, r in pairs])
        if a.shape != (len(texts), 384) or not np.array_equal(ix, z["indices"]):
            raise ValueError("Misaligned input vectors")
    return dict(zip(texts, a, strict=True)), meta["inputs"]


def features(w, root, dest, cohort, candidates, labels, prior, check, *, audit):
    """Only full menus contribute forecast rows. Preserve their original positions."""
    tags = held.SOURCES[cohort][1]
    keys, pairs, valid = [], [], []
    for key, (source, prompt, answers) in candidates.items():
        if source not in tags:
            continue
        if len(answers) != len(labels):
            raise ValueError("Incomplete policy roster")
        keys.append(key)
        valid.append(all(answers))
        if valid[-1]:
            pairs.extend((prompt, reply) for reply in answers)
    if not keys:
        raise ValueError("No cases for requested source")
    complete = np.array(valid, dtype=bool)
    x = np.full((len(keys), len(labels), 770), np.nan)
    meta = None
    if pairs:
        if not audit:
            dest.mkdir(parents=True, exist_ok=True)
        design, meta = natural.encode_pairs(
            w, root, dest, cohort, pairs, check, prior, audit=audit
        )
        x[complete] = design.reshape(int(complete.sum()), len(labels), 770)
    return keys, complete, x, meta


def projections(w, root, block, receipts, study, check, *, audit=False):
    """Yield private predictions and aggregate input pins, never a new human label."""
    from r46_targets import cohort_list

    labels, candidates = menus(root, block, receipts, study, check)
    folder = root / "generated" / block / str(study)
    for parent in [268] if study == 268 else [268, 269]:
        human = gpu.load(root, f"TP{parent}-human")["cohorts"]
        for name, fields, inputs in cohort_list(
            root, parent, check, cheng_only=parent != study
        ):
            studies, _, targets = held.SOURCES[name]
            if study not in studies:
                raise ValueError("Incorrect parent for response model")
            check()
            if set(fields) != targets:
                raise ValueError("Changed target list")
            fit = human[name]
            if "held" in fit:
                yield name, {"held": fit["held"]}, {}
                continue
            prior = prior_bank(root, name, inputs[0], fit["features"])
            keys, complete, x, meta = features(
                w,
                root,
                folder / name,
                name,
                candidates,
                labels,
                prior,
                check,
                audit=audit,
            )
            forecasts = {}
            for field in fields:
                check()
                forecasts[field] = held.score(
                    root, block, receipts, study, name, field, keys, labels, complete, x
                )
            yield (
                name,
                {
                    "menus": len(keys),
                    "complete": int(complete.sum()),
                    "order": gpu.h([keys, labels, complete.tolist()]),
                    "features": meta,
                },
                forecasts,
            )
