"""One exploratory power check, using fixed predictors and newly generated outcomes."""
import time

import numpy as np


def design16(scores, groups, rate, typed, seed):
    from scipy.special import expit

    if not np.isfinite(scores).all() or not np.all(scores.std(axis=0) > 0):
        raise ValueError("Design requires varying, finite readings")
    rng = np.random.default_rng(seed)
    z = (scores - scores.mean(axis=0)) / scores.std(axis=0)
    levels = rng.standard_normal(int(groups.max()) + 1)
    logit = np.log(rate / (1-rate)) + levels[groups] + typed*(z[:, 0]-z[:, 1])
    return z, rng.binomial(1, expit(logit))


def empirical16(w, root, check, name, crossing, pairing, labels):
    import word_table_lane as lane
    from rapid_gpu import require_pin
    from w39_week42_r44_pairs import operator

    op, qual = operator(w, "spark")
    parents = {"count": "3a5d50f664363a3e4f7c37d749ec5aca68dd88f32528da79cd5776e7027d92b3",
               "confirm": "f4ce88e261c73936149140ab6df4ac7d15c8be1785417878f8f3033ef590a0cd",
               "cal": "1e13e62a3b54748378db15399f4f2297e21d91f708700c9632bb81b1e261cd6f"}
    for suffix, pin in parents.items():
        require_pin(root / ("TP199-"+suffix+".json"), pin)
    source = lane.read(root / "TP199-count.json")["result"]
    control = lane.read(root / "TP199-cal.json")["result"]
    if (name != "TP199-design" or list(labels) != source["eligible"]
            or control["qualificationPin"] != qual or control["smallest"] != .1):
        raise ValueError("Wrong parent")
    path = root / "capped.npz"
    require_pin(path, source["panelPin"])
    with np.load(path, allow_pickle=False) as p:
        group, half, scores = p["group"], p["half"], p["ten"][:, 4:9]
        controls = {"length": p["length"], "sender_admin": p["admin"]}
    rate = control["settings"]["rate"]
    save = root / "design-progress.json"
    ledger = lane.read(save) if save.exists() else {"parents": parents, "draws": []}
    if ledger["parents"] != parents or scores.shape != (75258, 5):
        raise ValueError("Prior panel changed")
    cells = []
    offset = 0
    for i, (t, n) in enumerate(((0., 100), (.1, 20))):
        rows = []
        for j in range(n):
            check()
            seed = [199, i, j]
            if offset == len(ledger["draws"]):
                start = time.monotonic()
                z, y = design16(scores, group, rate, t, seed)
                readings = dict(zip(labels, z.T, strict=True))
                fits = [crossing(op, half == h, y, group, readings, controls, check) for h in (0, 1)]
                hits = set(pairing(fits[0], labels)) & set(pairing(fits[1], labels))
                ledger["draws"].append({"seed": seed, "seconds": time.monotonic()-start,
                                        "void": sum(v["interval"] is None for f in fits for v in f.values()),
                                        "any": bool(hits), "target": ("SADNESS", "RAGE") in hits})
                lane.write(save, ledger)
            row = ledger["draws"][offset]
            if row["seed"] != seed:
                raise ValueError("Unbound trial")
            rows.append(row)
            offset += 1
        cells.append({"typed": t, "n": n, **{k: sum(row[k] for row in rows)
                                             for k in ("any", "target", "void", "seconds")}})
    if offset != len(ledger["draws"]):
        raise ValueError("Extra trials")
    return {"parents": parents, "rows": len(group), "panelPin": source["panelPin"], "cells": cells,
            "qualificationPin": qual, "progressPin": lane.pin(save), "exploratory": True}

