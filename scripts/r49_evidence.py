"""TP287. Reconstruct held support from signed caches after release, without new fits."""

import hashlib
from itertools import combinations
from pathlib import Path

import numpy as np
import r49_cones as cones
import r49_stage as stage
import r49_temporal as temporal

UNIT = stage.UNIT


def saved(path, pin, link):
    if stage.pin(path) != pin:
        raise ValueError("changed phase file")
    with np.load(path, allow_pickle=False) as z:
        if z["binding"].item() != link:
            raise ValueError("cache lineage mismatch")
        return {k: z[k] for k in z.files if k != "binding"}


def breakdown(points, lookup, key, scripted):
    where = {}
    for role in cones.ROLES:
        idx = lookup[f"{key}-{role}"]
        if (
            idx.ndim != 1
            or idx.dtype.kind not in "iu"
            or not len(idx)
            or idx.min() < 0
            or idx.max() >= len(points)
            or len(np.unique(idx)) != len(idx)
        ):
            raise ValueError("invalid clock lookup")
        where[role] = points[idx]
    for first, second in combinations(where.values(), 2):
        for col in (2, 3) if scripted else (2,):
            if np.intersect1d(first[:, col], second[:, col]).size:
                raise ValueError("overlapping role")
    return where


def replay_panel(folder, tag, row, binding, check):
    """Read low-layer inputs from the recorded holdout draw, never the corpus."""
    path = folder / tag
    keys = path / "keys.npz"
    with np.load(keys, allow_pickle=False) as rec:
        if stage.pin(keys) != row["addresses"]:
            raise ValueError("changed addresses")
        points = rec["points"]
        lookup = {k: rec[k] for k in rec.files if k not in ("binding", "points")}
        link = temporal.digest(
            [binding, tag, row["sourceIndex"], temporal.pin_points(points)]
        )
        if (
            rec["binding"].item() != link
            or points.shape != (row["uniqueTicks"], 4)
            or points.dtype.kind not in "iu"
            or (points[:, :2] < 0).any()
            or len(np.unique(points[:, :2], axis=0)) != len(points)
            or np.any(np.diff(points[:, 0]) < 0)
        ):
            raise ValueError("changed sampling plan")
    pieces = []
    for i, (sl, pin) in enumerate(
        zip(temporal.slices(points), row["chunks"], strict=True)
    ):
        check()
        source = path / f"ticks-{i:03}.npz"
        expected = temporal.digest([link, temporal.pin_points(points[sl])])
        piece = saved(source, pin, expected)["low"]
        if len(piece) != len(points[sl]) or not np.isfinite(piece).all():
            raise ValueError("invalid held cache")
        pieces.append(piece)
    low = np.concatenate(pieces)
    del pieces
    fits = {}
    parent = temporal.digest([link, row["addresses"], row["chunks"]])
    halves = (0, 1) if tag in ("crema", "C3b") else (None,)
    if len(row["folds"]) != 5 * len(halves) or len(lookup) != 3 * len(row["folds"]):
        raise ValueError("missing fitted split")
    for fold in range(5):
        for half in halves:
            check()
            key = f"{fold}-{half}"
            selected = breakdown(points, lookup, key, half is not None)
            draws = {k: temporal.pin_points(a) for k, a in selected.items()}
            child = temporal.digest([parent, f"{UNIT}:{tag}:{key}", draws])
            fit = saved(path / f"fit-{key}.npz", row["folds"][key], child)
            if "missing" in fit:
                fits[fold, half] = {"available": False, "reason": fit["missing"].item()}
                continue
            part = {"test": {"low": low[lookup[key + "-test"]]}}
            fits[fold, half] = cones.replay(
                fit, part, selected, f"{UNIT}:{tag}:{fold}:joint"
            )
    summary = cones.summarize(fits, halves)
    if any(row[k] != value for k, value in summary.items()):
        raise ValueError("empirical replay mismatch")
    return summary


def check_route(result):
    """An inconclusive test or a failed control cannot authorize a fallback."""
    passed = result["bank"]["passed"]
    if (
        result["phase"] != "support"
        or result["distilled"]
        or result["liveQualified"]
        or result["empirical"] != passed
        or (not passed and result["sources"])
    ):
        raise ValueError("invalid phase disposition")
    route = temporal.route(result["sources"]) if passed else None
    if result["eligibleTarget"] != route or result["partial"] != (route is not None):
        raise ValueError("wrong projection decision")
    return route


def verify_support(root, check):
    """Use for both failed and successful gates. All held files stay on the workstation."""
    row = stage.verified(root, UNIT)
    rec = stage.read(stage.result_path(root, UNIT))
    plan = stage.read(root / rec["block"] / "plan.json")
    scripts = plan["scripts"]
    bank = row["bank"]
    pins, extract, swap, _ = temporal.parents(root)
    protocols = Path("docs/exchange/r49/dec30a")
    control_code = "".join(
        scripts[f"r49_{name}.py"] for name in ("rays", "support", "discovery")
    )
    operator = hashlib.sha256(
        (control_code + stage.pin(protocols / "DISCOVERY.md")).encode()
    ).hexdigest()
    binding = temporal.digest([pins, temporal.PROTOCOL, bank, scripts])
    folder = root / "temporal" / binding
    control = folder / "control.json"
    if (
        row["protocol"] != temporal.PROTOCOL
        or stage.pin(protocols / "TEMPORAL.md") != temporal.PROTOCOL
        or bank["operator"] != operator
        or row["binding"] != binding
        or row["parents"] != pins
        or row["partnerEligible"] != swap["passed"]
        or stage.pin(control) != row["control"]
        or stage.read(control) != bank
    ):
        raise ValueError("unbound support result")
    check_route(row)
    if temporal.verify_bank(root, bank, check):
        for tag in temporal.SOURCES:
            panel = row["sources"][tag]
            if panel["sourceIndex"] != extract["panels"][tag]["index"]:
                raise ValueError("unbound speech source")
            replay_panel(folder, tag, panel, binding, check)
    return row


def verify_coverage(row, support):
    """Validate the second phase's public accounting independently of its file reader."""
    route = check_route(support)
    if route is None or row["route"] != route or row["phase"] != stage.PHASE:
        raise ValueError("unqualified projection")
    stats, fits, counts = row["comparison"], row["fits"], row["counts"]
    if (
        set(counts) - {"short", "pastEnd", "used"}
        or sum(counts.values()) != 17689
        or min(counts.values()) < 0
        or not 0 < row["usedSides"] <= 481
        or not 0 <= row["truncated"] <= row["over256"] <= counts["used"]
        or stats["segments"] != counts["used"]
        or stats["resamples"] != 2000
        or stats["components"] != 27
        or np.shape(stats["ci95"]) != (2,)
        or not np.isfinite(stats["ci95"]).all()
        or stats["ci95"][0] > stats["ci95"][1]
        or len(fits) != 5
        or [f["k"] for f in fits] != support["sources"]["seamless"]["fittedSizes"]
        or sum(f["groups"] for f in fits) != stats["components"]
        or sum(f["held"] for f in fits) != stats["segments"]
        or row["temperature"] != (1.5 if route == "discrete" else None)
        or row["loss"] != ("KL" if route == "discrete" else "mean squared error")
    ):
        raise ValueError("projection coverage mismatch")
    for arm in ("baseline", "head"):
        mean = sum(f["groups"] * f[arm] for f in fits) / stats["components"]
        if not np.isclose(stats[arm], mean, rtol=0, atol=1e-12):
            raise ValueError("group weights differ")
    if not np.isclose(
        stats["gain"], stats["baseline"] - stats["head"], rtol=0, atol=1e-12
    ):
        raise ValueError("reversed loss difference")
