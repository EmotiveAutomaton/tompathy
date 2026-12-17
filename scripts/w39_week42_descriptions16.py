"""TP197 and TP200. Reuse the bound, local observations and report descriptions only."""

import importlib.util
import itertools
import time

import numpy as np
import tp197_line as line
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_crossing import direction16
from w39_week42_line16 import cached, census, source_fit
from w39_week42_r44 import BUNDLE_PIN
from w39_week42_r44_bind import EVENTS
from w39_week42_r44_pairs import operator, projection

NAMES = ("fear", "anger", "disgust", "shame", "guilt")
COMPARE = {
    "fear_less_anger": {"fear": 1, "anger": -1},
    "sadness_less_anger": {"anger": -1},
}
LEGS = {
    "fear": [
        ("15", "fear_less_anger", 1),
        ("15", "sadness_less_anger", 1),
        ("21", "fear_less_anger", 1),
        ("21", "sadness_less_anger", -1),
    ],
    "shame": [
        ("15", "anger", -1),
        ("15", "shame", -1),
        ("35", "anger", -1),
        ("35", "shame", 1),
    ],
}
PAIRS = ("15", "21", "35")
FIELDS = (
    "unpleasantness",
    "urgency",
    "effort",
    "attention",
    "not_consider",
    "accept_conseq",
)


def pair_fit(op, codes, key):
    k, r = (int(t) - 1 for t in key)
    person, feeling = np.nonzero((codes == k) | (codes == r))
    x = np.column_stack([feeling == line.FEEL.index(label) for label in NAMES])
    result = op.run(
        (codes[person, feeling] == k).astype(int),
        x,
        person,
        x_names=list(NAMES),
        contrasts=COMPARE,
        linear=False,
    )
    if result["void"]:
        return {"counts": result["counts"], "void": result["reason"], "slopes": {}}
    return {
        "counts": result["counts"],
        "void": None,
        "slopes": {**result["coef"], **result["contrast"]},
    }


def patterns(fits):
    return {
        name: all(
            direction16(fits[key]["slopes"].get(field)) == side
            for key, field, side in legs
        )
        for name, legs in LEGS.items()
    }


def comparisons(week, name, dest, check):
    codes, base = census(week)
    op, qual = operator(week, "workstation")
    ref = week / "cards/TP197-line/result.json"
    fitted = source_fit(ref, base)
    cal = week / "cards/TP197-cal-line/result.json"
    calibration = lane.read(cal)
    require_pin(ref, calibration["sourcePin"])
    n = calibration["cells"]["PLAIN"]["n"]
    base.update(qualificationPin=qual, calibrationPin=lane.pin(cal))
    if name == "TP197-table":
        p = week / "cards/TP197-signs/result.json"
        saved = lane.read(p)
        if any(saved[k] != v for k, v in base.items()):
            raise ValueError("Signs were measured on a different panel")
        fits = saved["fits"]
        for a, b in itertools.combinations("12345", 2):
            if a + b not in fits and b + a not in fits:
                check()
                fits[a + b] = pair_fit(op, codes, a + b)
        if len(fits) != 10:
            raise ValueError("Expected all ten distinct pairs")
        return dict(base, fits=fits, signsPin=lane.pin(p))
    fits = {key: pair_fit(op, codes, key) for key in PAIRS}
    rows = []
    for seed in range(n):
        check()
        path = cal.parent / f"PLAIN-{seed:03d}.json"

        def one(seed=seed, path=path):
            trial = line.make_codes(np.asarray(fitted["theta"]), codes >= 0, seed=seed)
            counts = [np.bincount(t[t >= 0], minlength=5).tolist() for t in trial.T]
            if counts != lane.read(path)["value"]["table"]:
                raise ValueError("Generated reports differ from the fitted table")
            out = {key: pair_fit(op, trial, key) for key in PAIRS}
            return dict(
                patterns(out), void=sum(bool(row["void"]) for row in out.values())
            )

        rows.append(
            cached(
                dest / f"seed-{seed:03d}.json",
                dict(base, seed=seed, tablePin=lane.pin(path)),
                one,
            )["value"]
        )
    return dict(
        base,
        fits=fits,
        patterns=patterns(fits),
        madeSets=n,
        made={k: sum(row[k] for row in rows) for k in (*LEGS, "void")},
    )


def saved_needs(week, check):
    from tompathy_engine.packs.trigger import TAG_MAP_V2, TAGS
    from w39_week42_topup_bindings import isear_rows

    root = week.parent / "person-teacher/cb"
    parent = week / "cards/TP175-bind/result.json"
    binding = lane.read(week / "cards/TP197-bind/result.json")["second"]
    require_pin(parent, binding["tagsPin"])
    saved = lane.read(parent)
    meta = root / "isear-meta.json"
    require_pin(meta, saved["sourcePin"])
    ids = [r[0] for r in isear_rows(meta)]
    mapped = [j for j, tag in enumerate(TAGS) if tag in TAG_MAP_V2]
    batches = []
    for start in range(0, len(ids), 128):
        check()
        path = root / "frozen-b/isear" / f"{start:07d}.npz"
        require_pin(path, saved["frozenBatchPins"][path.name])
        with np.load(path, allow_pickle=False) as batch:
            if batch["ids"].tolist() != ids[start : start + 128]:
                raise ValueError("Original tag roster changed")
            batches.append(batch["values"][:, mapped])
    needs = np.vstack(batches)
    if needs.shape != (7666, 17) or not np.isfinite(needs).all():
        raise ValueError("Need incomplete or misaligned")
    return needs, binding


def after_needs(week, check):
    from w39_week42_r44_strength import operator as blocks_operator

    op, qual = blocks_operator(week, "workstation")
    need, bound = saved_needs(week, check)
    y, feeling, people, pin = projection(week)
    if pin != bound["projectionPin"]:
        raise ValueError("Mismatched projections")
    take = np.isin(feeling, line.FEEL) & np.isfinite(y["coping"])
    ok = take & np.isfinite(y["intensity"]) & np.isfinite(y["pleasantness"])
    design = {
        "need": need[ok],
        "intensity": (y["intensity"][ok, None] == [2, 3, 4]),
        "pleasant": (y["pleasantness"][ok] == 1),
        "feeling": (feeling[ok, None] == list(NAMES)),
    }
    outcome = (y["coping"][ok, None] == np.arange(1, 6)).astype(float)
    check()
    fit = op.run(
        outcome,
        design,
        people[ok],
        ["need", "intensity", "pleasant"],
        [("feeling_after_need", [], ["feeling"])],
        n_folds=5,
        ridge=1.0,
        B=500,
        n_shuffle=50,
        seed=0,
    )
    step = fit["steps"].get("feeling_after_need", {})
    return {
        "descriptionOnly": True,
        "rows": int(ok.sum()),
        "dropped": int((take & ~ok).sum()),
        "respondents": len(set(people[ok])),
        "void": fit["void"],
        "reason": fit["reason"],
        "qualificationPin": qual,
        "tagsPin": bound["tagsPin"],
        "projectionPin": pin,
        "mean_gain": step.get("mean_gain"),
        "shuffles": step.get("shuffles"),
    }


def crossings(table):
    # Include direction in the identity so reversing any one of four signs precludes confirmation.
    output = set()
    for a, b in itertools.combinations(NAMES, 2):
        signs = {
            k: tuple(direction16(table[l]["columns"][k]["d"]) for l in (a, b))
            for k in FIELDS
        }
        for x, y in itertools.permutations(FIELDS, 2):
            if (
                all(signs[x])
                and all(signs[y])
                and signs[x][0] == signs[x][1]
                and signs[y][0] != signs[y][1]
            ):
                output.add((a, b, x, y, *signs[x], *signs[y]))
    return output


def event_half(week, half, check):
    from w39_event import RATINGS
    from w39_week42_event_plain import half_mask

    qual = week / "cards/TP183-qualify-workstation/result.json"
    proof = lane.read(qual)
    head = proof["selftests"]["operators"]["diff"]
    bound = week / "cards/TP197-bind/result.json"
    if (
        not head["passed"]
        or proof["bundlePin"] != BUNDLE_PIN
        or lane.read(bound)["files"]["events.npz"] != EVENTS
    ):
        raise ValueError("Missing difference qualification or changed inventory")
    path = week / "bundle44/ops/op_diff.py"
    require_pin(path, head["sha256"])
    spec = importlib.util.spec_from_file_location("r44_diff", path)
    op = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(op)
    events = week / "copies/events.npz"
    require_pin(events, EVENTS)
    with np.load(events, allow_pickle=False) as saved:
        people = saved["writer"]
        mask = half_mask(people, half)
        writer, label = people[mask], saved["emotion"][mask]
        z = saved["Y"][mask][:, [RATINGS.index(field) for field in FIELDS]]
    table = {}
    for feeling in NAMES:
        check()
        fit = op.run(z, label, feeling, "sadness", writer, names=list(FIELDS))
        if fit["void"]:
            raise ValueError("Missing feeling in the bound half")
        table[feeling] = fit
    matches = crossings(table)
    data = {
        "table": table,
        "half": half,
        "writers": len(set(writer)),
        "reports": len(z),
        "eventsPin": EVENTS,
        "descriptionOnly": True,
        "qualificationPin": lane.pin(qual),
        "bindingPin": lane.pin(bound),
    }
    if half == 0:
        return dict(data, found=len(matches))
    parent = week / "cards/TP200-find/result.json"
    saved = lane.read(parent)
    if (
        saved["eventsPin"] != EVENTS
        or saved["half"] != 0
        or saved["qualificationPin"] != lane.pin(qual)
    ):
        raise ValueError("Different discovery sample")
    first = crossings(saved["table"])
    return dict(
        data,
        found=len(first),
        confirmed=sorted(first & matches),
        findPin=lane.pin(parent),
    )


def describe(week, name, dest, check):
    start = time.monotonic()
    if name in ("TP197-signs", "TP197-table"):
        out = comparisons(week, name, dest, check)
    elif name == "TP197-name":
        out = after_needs(week, check)
    elif name in ("TP200-find", "TP200-confirm"):
        out = event_half(week, int(name.endswith("-confirm")), check)
    else:
        raise ValueError(name)
    return dict(out, seconds=time.monotonic() - start)
