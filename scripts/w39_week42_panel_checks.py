"""TP168 and TP169 checks prompted by the completed paired-reader comparisons."""

from functools import partial
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_blocks import writer_halves
from w39_week42_cards import old_panels, qualified
from w39_week42_event_repeat import adds_draws
from w39_week42_paired_extension import fit_pair, saved
from w39_week42_wave_extension import (
    PINS,
    impact_inputs,
    impact_pair,
    replaced,
    signed,
)

PARENTS = {
    "TP171-waves-comparisons": "d221813e6244867d6a2a2b8dd837ed755ccf008d5f5b38e8c55a1dcc1aaee30c",
    "TP168-TP163-TP94h": "8a47f160e09de4e7b3b5b095c9b8f11118a56bbbf6df7e36df9d889879ce6724",
    "TP171-coso-comparisons": "91be0539ee9f7476c31d1755a08a2326e65514bb9f897f9f7db98b1c467af0c8",
    "TP168-TP163-TP97a": "d51660ec001e4a343ddd3ce4bcfcb9010a1fbe80d4ec96b6b463cff8e763722c",
}


def source(week, name):
    p = week / "cards" / name / "result.json"
    require_pin(p, PARENTS[name])
    return lane.read(p)


def split(people, keep):
    keys, inv = np.unique(people[keep], return_inverse=True)
    halves = writer_halves(keys.tolist())[inv]
    for h in (0, 1):
        pick = keep.copy()
        pick[keep] = halves == h
        yield h, pick


def continue_adds(op, dest, binding, first, y, x, plain, people, check):
    old = first["shuffles"]
    if (
        old["n"] != 200
        or not 10 <= old["adds"] <= 20
        or first["counts"]["n"] != len(y)
        or first["counts"]["m"] != 1
        or first["counts"]["n_folds"] != 5
        or first["counts"]["ridge"] != 1.0
    ):
        raise ValueError("Ineligible original shuffle panel")
    done = []
    if dest.exists():
        rec = lane.read(dest)
        done = rec["passes"]
        if (
            rec["binding"] != binding
            or len(done) > 200
            or not all(type(x) is bool for x in done)
        ):
            raise ValueError("Second shuffle checkpoint differs")
    for passed in adds_draws(
        op,
        y,
        x,
        plain,
        people,
        skip=200 + len(done),
        count=200 - len(done),
        bootstrap=first["counts"]["B"],
        check=check,
    ):
        done.append(passed)
        lane.write(dest, {"binding": binding, "passes": done})
    if len(done) != 200:
        raise ValueError("Incomplete second shuffle batch")
    total = old["adds"] + sum(done)
    return {
        "first": old["adds"],
        "second": sum(done),
        "combined": total,
        "total": 400,
        "increment": first["mean"]["adds"],
        "texts": len(y),
        "writers": len(set(people)),
        "secondCheckpoint": lane.pin(dest),
    }


def event_check(week, check, *, unit):
    name = "TP171-waves-comparisons"
    reg = source(week, name)
    plan = "TP163-TP94h"
    path = week / "cards" / plan / "result.json"
    require_pin(path, PINS[plan])
    op = qualified(week, "lead")
    y, heads, plain, who, _, _, _, _, ip = impact_inputs(week, plan, check)
    people, ids, eb, ew, _ = old_panels(week, "waves-events")
    original = lane.read(path)
    if (
        not np.array_equal(people, who)
        or not np.array_equal(signed(eb), plain[:, 1])
        or any(original["pins"][k] != v for k, v in ip.items())
        or reg["parents"][plan] != PINS[plan]
    ):
        raise ValueError("Event panel changed")
    ratings = replaced(ids, signed(eb), signed(ew))
    dest = week / "cards" / unit
    pins = {
        name: PARENTS[name],
        plan: PINS[plan],
        "operator": lane.pin(Path(op.__file__)),
    }
    panels = {}
    if unit == "TP169-TP171-waves-adds":
        x = heads["PLAY-minus-SADNESS"]
        valid = np.isfinite(y) & np.isfinite(x)
        first = reg["panels"]["mean"]["impact-difference"]
        if (valid.sum(), len(set(who[valid]))) != (first["texts"], first["writers"]):
            raise ValueError("Impact roster changed")
        base = np.column_stack([plain[:, 0], ratings["mean"]])
        panels["mean"] = continue_adds(
            op,
            dest / "second.json",
            pins,
            first["result"],
            y[valid],
            x[valid],
            base[valid],
            who[valid],
            check,
        )
    elif unit == "TP168-TP171-waves":
        prev = "TP168-TP163-TP94h"
        halves = source(week, prev)["panels"]
        pins[prev] = PARENTS[prev]
        for arm, x in ratings.items():
            panel = panels[arm] = {}
            valid = np.isfinite(y) & np.isfinite(x)
            if not np.array_equal(valid, np.isfinite(y) & np.isfinite(signed(eb))):
                raise ValueError("Different event rating coverage")
            for h, ix in split(who, valid):
                key = str(h)
                task = partial(
                    impact_pair,
                    op,
                    y[ix],
                    x[ix],
                    plain[ix, :1],
                    who[ix],
                    [1.0],
                    "pleasantness",
                )
                panel[key] = saved(dest, arm + "-" + key, pins, task, check)
                if any(panel[key][k] != halves[key][k] for k in ("writers", "texts")):
                    raise ValueError("Event half changed")
    else:
        raise ValueError("Unknown paired event check")
    return {"unit": unit, "parents": pins, "panels": panels}


def social_halves(week, check, op, y, x, people, scores, features, rel, cal, refs):
    name, prev = "TP171-coso-comparisons", "TP168-TP163-TP97a"
    reg, halves = source(week, name), source(week, prev)["halves"]
    if reg["parents"] != refs:
        raise ValueError("Paired social inputs changed")
    pins = {k: PARENTS[k] for k in (name, prev)}
    unit = "TP168-TP171-coso"
    dest = week / "cards" / unit
    panels = {}
    for role, plain in features.items():
        panel = panels[role] = {}
        for label in ("contact", "network"):
            first = reg["panels"][role]["pairs"]["frozen-" + label]
            target = y[:, scores.index(label)]
            good = np.isfinite(x) & np.isfinite(target)
            if (
                first["rule"]["forClaim"] != "kept"
                or good.sum() != first["result"]["counts"]["n"]
            ):
                raise ValueError("Paired outcome lacks a kept parent")
            for h, ix in split(people, good):
                key = f"{label}-{h}"
                if ix.sum() != halves[key]["writers"]:
                    raise ValueError("Social half changed")
                task = partial(
                    fit_pair,
                    op,
                    target[ix],
                    x[ix],
                    plain[ix],
                    rel[role],
                    halves[key]["forms"]["length"],
                    cal,
                    group=people[ix],
                    score_names=[label],
                )
                panel[key] = saved(dest, role + "-" + key, pins, task, check)
    return {"unit": unit, "parents": pins, "panels": panels}
