"""Exploratory omission of one personal prompt at a time on common writers."""

from functools import partial

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_paired_extension import saved
from w39_week42_panel_checks import PARENTS, source

UNIT = "TP168-coso-prompts"
PARENT = "0bc3aa37c3f2ce726f72336f0406ecdc61c843170dab4d75673fa99926fb5e87"


def masks(kinds):
    labels = ("past", "yesterday", "future")
    if set(kinds) != {"cookie", *labels}:
        raise ValueError("Unexpected prompt roster")
    personal = kinds != "cookie"
    return {
        **{k: kinds == k for k in labels},
        **{"without-" + k: personal & (kinds != k) for k in labels},
    }


def compare(
    week, check, op, kinds, people, groups, lengths, tones, frozen, y, scores, refs
):
    from w39_social import means

    path = week / "cards/TP168-TP171-coso/result.json"
    require_pin(path, PARENT)
    name = "TP171-coso-comparisons"
    reg = source(week, name)
    if reg["parents"] != refs or lane.read(path)["parents"][name] != PARENTS[name]:
        raise ValueError("Full and split social panels differ")
    pins = {name: PARENTS[name], "TP168-TP171-coso": PARENT}
    dest = week / "cards" / UNIT
    people_n = len(people)
    by_prompt = masks(kinds)
    features = {}
    common = np.ones(people_n, dtype=bool)
    for label, rows in by_prompt.items():
        values = {
            k: means(z[rows], groups[rows], people_n)
            for k, z in {"x": frozen, "length": lengths, **tones}.items()
        }
        features[label] = values
        common &= np.all(np.isfinite(np.stack(list(values.values()))), axis=0)
    panels = {role: {} for role in tones}
    size = {}
    for outcome in ("contact", "network"):
        target = y[:, scores.index(outcome)]
        valid = common & np.isfinite(target)
        full = reg["panels"]["B"]["pairs"]["frozen-" + outcome]["result"]["counts"]["n"]
        if not 300 <= valid.sum() <= full:
            raise ValueError("Unexpected common survey panel")
        size[outcome] = {
            "original": full,
            "common": int(valid.sum()),
            "excluded": int(full - valid.sum()),
        }
        for role, panel in panels.items():
            out = panel[outcome] = {}
            for label, values in features.items():
                plain = np.column_stack([values["length"], values[role]])
                task = partial(
                    op.run,
                    target[valid],
                    values["x"][valid],
                    plain[valid],
                    group=people[valid],
                    score_names=[outcome],
                    n_folds=5,
                    B=2000,
                    n_shuffle=200,
                    seed=0,
                )
                out[label] = saved(dest, f"{role}-{outcome}-{label}", pins, task, check)
    return {
        "unit": UNIT,
        "parents": pins,
        "panels": panels,
        "writers": size,
        "texts": {k: int(v.sum()) for k, v in by_prompt.items()},
        "limit": "Exploratory ordinary leads on common writers. No calibrated decision.",
    }
