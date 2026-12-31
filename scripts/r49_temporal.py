"""TP287 unselected temporal support phase. Offline only, no text fit or HUD."""

import hashlib
import json
import os
from collections import Counter
from pathlib import Path

import numpy as np
import r49_cones as cones
import r49_discovery as discovery
import r49_lock as lock
import r49_scrub as scrub
import r49_ticks as ticks
import word_table_lane as lane

UNIT = "TP287-cones-and-words"
PROTOCOL = "127da4f5b01c871593b37277b9eb847735bd3c1ead8ead52ea88712bafdb1f05"
SOURCES = ("seamless", "crema", "C3b", "C3")
PARENTS = (
    "TP287-bind",
    "TP287-cal",
    "TP287-supportgate-cal",
    "TP287-extract",
    "TP287-swap-cal",
    scrub.AUDIT,
    "TP287-ext-formants",
)


def digest(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, allow_nan=False).encode()
    ).hexdigest()


def pin_points(table):
    return hashlib.sha256(
        np.ascontiguousarray(table, dtype="<i8").tobytes()
    ).hexdigest()


def worker(root):
    snap = Path(__file__).resolve().parent
    block = snap.parent
    if (
        os.name != "nt"
        or os.environ.get("CUDA_VISIBLE_DEVICES") != "-1"
        or snap.name != "snapshot"
        or block.parent != root
        or not block.name.startswith("dec30a-w")
    ):
        raise RuntimeError("support requires the frozen workstation worker")
    plan = lane.read(block / "plan.json")
    owner = lane.read(block / "owner.json")
    native = owner["native"]
    if (
        plan["block"] != block.name
        or plan["identity"] != lock.IDENTITY
        or plan["packet"] != lock.PACKET
        or plan["owner"] != lane.identity()
        or plan["owner"]
        != {"pid": native["pid"], "createdTicks": native["created_ticks"]}
        or plan["registration"] != lane.pin(root / "registration.json")
        or owner["projected_peak_ram_GiB"] != 14
        or owner["card"] != "ToMpathy-" + block.name
        or UNIT not in plan["units"]
        or lane.read(block / "active.json")["unit"] != UNIT
    ):
        raise RuntimeError("missing support admission")
    for p in (root.parents[1] / "bench/two-day-scoring.lock", Path(owner["lease"])):
        if lane.read(p)["native"] != native:
            raise RuntimeError("wrong CPU lease")
    for module in (cones, discovery, scrub, ticks, discovery.support, discovery.rays):
        if Path(module.__file__).resolve().parent != snap:
            raise RuntimeError("unfrozen temporal dependency")
    for name, pin in plan["scripts"].items():
        if lane.pin(snap / name) != pin:
            raise RuntimeError("frozen script mismatch")
    return block, plan


def parents(root):
    result = {k: scrub.prerequisite(root, k) for k in PARENTS}
    pins = {k: lane.pin(root / "results" / (k + ".json")) for k in PARENTS}
    extract = result["TP287-extract"]
    swap = result["TP287-swap-cal"]
    audit = result[scrub.AUDIT]
    if (
        not result["TP287-cal"]["passed"]
        or not result["TP287-supportgate-cal"]["passed"]
        or extract["n"] != 23197
        or extract["resolution"] != 125
        or extract["acoustic"] != 250
        or extract["causal"]
        or swap["waveProof"]["inputs"] != extract["n"]
        or swap["waveProof"]["receipt"] != pins["TP287-extract"]
        or result["TP287-ext-formants"]["parent"] != pins[scrub.AUDIT]
        or audit["protocol"] != scrub.PROTOCOL
        or audit["reextracted"]
    ):
        raise ValueError("incomplete or changed parent chain")
    return pins, extract, swap, audit


def verify_bank(root, bank, check):
    """Recompute the decision and ordered digest from the cached records, no new draws."""
    operator = bank["operator"]
    if len(operator) != 64 or len(bytes.fromhex(operator)) != 32:
        raise ValueError("invalid control digest")
    counts = Counter()
    selected = {k: Counter() for k in ("null", "plant")}
    chain = hashlib.sha256()
    for index in range(200):
        for kind, selections in selected.items():
            check()
            path = root / "learned-bank" / operator / f"{kind}-{index:03}.json"
            item = lane.read(path)
            row = item["result"]
            if (
                (item["index"], item["kind"], item["operator"])
                != (index, kind, operator)
                or row["unselected"] != 576
                or row["groups"] != 12
                or row["referenceRows"] != 1152
            ):
                raise ValueError("wrong learned control")
            cones.verify_grid(row)
            counts[kind] += int(row["call"])
            selections[f"{row['method']}/{row['k']}"] += 1
            chain.update(bytes.fromhex(lane.pin(path)))
    passed = discovery.decision(counts["null"], counts["plant"], bank["perBank"])
    if (
        bank["false"] != counts["null"]
        or bank["recovered"] != counts["plant"]
        or bank["selection"] != selected
        or bank["chain"] != chain.hexdigest()
        or passed != bank["passed"]
    ):
        raise ValueError("invalid calibration receipt")
    return passed


def address_map(plans):
    """One physical read per sampled recording even when folds share fit rows."""
    fields = [(i, k) for i in plans for k in cones.ROLES]
    panels = [plans[i][k] for i, k in fields]
    union, index = np.unique(np.vstack(panels), axis=0, return_inverse=True)
    if len(union) != len(np.unique(union[:, :2], axis=0)):
        raise ValueError("tick has conflicting component or script identity")
    indices = np.split(index.ravel(), np.cumsum([len(v) for v in panels])[:-1])
    lookup = {i: {} for i in plans}
    for (i, k), a, idx in zip(fields, panels, indices, strict=True):
        if not np.array_equal(union[idx], a):
            raise ValueError("address coalescing changed a draw")
        lookup[i][k] = idx
    return union, lookup


def slices(points, size=1024):
    start = 0
    while start < len(points):
        end = min(start + size, len(points))
        while end < len(points) and points[end, 0] == points[end - 1, 0]:
            end += 1
        yield slice(start, end)
        start = end


def load_bank(folder, source, inventory, points, binding, check):
    bank = {}
    pins = []
    for i, block in enumerate(slices(points)):
        check()
        path = folder / f"ticks-{i:03}.npz"
        chosen = points[block]
        link = digest([binding, pin_points(chosen)])
        values = scrub.part(
            path,
            link,
            lambda points=chosen: ticks.materialize(source, inventory, points, check),
        )
        if set(values) != {"low", "high", "form", "voiced", "burst"}:
            raise ValueError("wrong temporal fields")
        for key, arr in values.items():
            if len(arr) != len(chosen) or not np.isfinite(arr).all():
                raise ValueError("invalid temporal cache")
            if key not in bank:
                bank[key] = np.empty((len(points), *arr.shape[1:]), dtype=arr.dtype)
            bank[key][block] = arr
        pins.append(lane.pin(path))
    return bank, pins


def fit_one(folder, tag, fold, half, binding, bank, positions, addresses, check):
    key = f"{fold}-{half}"
    purpose = f"{UNIT}:{tag}:{key}"
    parts = {
        role: {k: bank[k][idx] for k in (bank if role == "fit" else ("low",))}
        for role, idx in positions.items()
    }
    path = folder / f"fit-{key}.npz"
    link = digest([binding, purpose, {k: pin_points(v) for k, v in addresses.items()}])

    def create():
        try:
            return cones.estimate(parts, addresses, purpose, check)
        except cones.InsufficientPanel as exc:
            return {"missing": str(exc)}

    row = scrub.part(path, link, create)
    if "missing" in row:
        return {"available": False, "reason": row["missing"].item()}, lane.pin(path)
    # The same actors receive the same multiplicities across the two script halves.
    replayed = cones.replay(row, parts, addresses, f"{UNIT}:{tag}:{fold}:joint")
    return replayed, lane.pin(path)


def panel(root, tag, extract, audit, folder, binding, check, report):
    source = root / "wave125" / tag
    path = source / "index.json"
    expected = extract["panels"][tag]
    if lane.pin(path) != expected["index"]:
        raise ValueError("unsigned source index")
    inventory = lane.read(path)
    if (
        len(inventory) != expected["rows"]
        or sum(x[2] // 4000 for x in inventory) != expected["ticks"]
    ):
        raise ValueError("wrong clock or recording count")
    population = ticks.identify(root, tag, inventory, audit, check)
    halves = (0, 1) if tag in ("crema", "C3b") else (None,)
    plans = {
        (f, h): ticks.plan(population, tag, f, h) for f in range(5) for h in halves
    }
    points, lookup = address_map(plans)
    directory = folder / tag
    directory.mkdir(exist_ok=True)
    link = digest([binding, tag, expected["index"], pin_points(points)])
    p = directory / "keys.npz"
    keys = scrub.part(
        p,
        link,
        lambda: dict(
            points=points,
            **{
                f"{f}-{h}-{name}": idx
                for (f, h), roles in lookup.items()
                for name, idx in roles.items()
            },
        ),
    )
    if not np.array_equal(keys.pop("points"), points) or len(keys) != len(plans) * 3:
        raise ValueError("invalid recorded sampling plan")
    for (f, h), roles in lookup.items():
        for name, idx in roles.items():
            if not np.array_equal(keys[f"{f}-{h}-{name}"], idx):
                raise ValueError("recorded draw differs")
    address_pin = lane.pin(p)
    report(source=tag, phase="read signed ticks", unique=len(points))
    bank, chunks = load_bank(directory, source, inventory, points, link, check)
    forecasts = {}
    fits = {}
    fit_binding = digest([link, address_pin, chunks])
    for (f, h), addresses in plans.items():
        check()
        report(source=tag, phase="nested fit", done=len(fits), total=len(plans))
        fits[f, h], forecasts[f"{f}-{h}"] = fit_one(
            directory, tag, f, h, fit_binding, bank, lookup[f, h], addresses, check
        )
    result = cones.summarize(fits, halves)
    return dict(
        result,
        addresses=address_pin,
        uniqueTicks=len(points),
        recordings=len(population.rows),
        folds=forecasts,
        chunks=chunks,
        sourceIndex=expected["index"],
    )


def route(rows):
    if set(rows) != set(SOURCES):
        raise ValueError("incomplete speech comparison")
    return {
        "supported": "discrete",
        "against": "continuous",
        "incomplete": None,
        "inconclusive": None,
    }[rows["seamless"]["status"]]


def guarded(root, folder, binding, extract, audit, bank, check, report):
    if not verify_bank(root, bank, check):
        return {
            "eligibleTarget": None,
            "empirical": False,
            "sources": {},
            "reason": "learned calibration failed",
        }
    rows = {}
    for tag in SOURCES:
        check()
        rows[tag] = panel(root, tag, extract, audit, folder, binding, check, report)
    return {"eligibleTarget": route(rows), "empirical": True, "sources": rows}


def run(root, check):
    block, plan = worker(root)
    check()
    protocol = Path("docs/exchange/r49/dec30a/TEMPORAL.md")
    if lane.pin(protocol) != PROTOCOL:
        raise ValueError("unregistered temporal analysis")
    pins, extract, swap, audit = parents(root)
    bank = discovery.calibrate(root, check)
    binding = digest([pins, PROTOCOL, bank, plan["scripts"]])
    folder = root / "temporal" / binding
    folder.mkdir(exist_ok=True, parents=True)
    control = folder / "control.json"
    if not control.exists():
        lane.write(control, bank)
    if lane.read(control) != bank:
        raise ValueError("control changed")

    def report(**kw):
        lane.write(block / "progress.json", dict(unit=UNIT, **kw))

    observed = guarded(root, folder, binding, extract, audit, bank, check, report)
    return dict(
        observed,
        phase="support",
        partial=observed["eligibleTarget"] is not None,
        binding=binding,
        parents=pins,
        protocol=PROTOCOL,
        control=lane.pin(control),
        bank=bank,
        partnerEligible=swap["passed"],
        distilled=False,
        liveQualified=False,
    )


def verified_target(root, check):
    """Downstream only. Require a released, verified support phase and intact forecasts."""
    result = scrub.prerequisite(root, UNIT)
    pins, extract, swap, _ = parents(root)
    if (
        result["phase"] != "support"
        or result["protocol"] != PROTOCOL
        or result["parents"] != pins
        or result["partnerEligible"] != swap["passed"]
        or not result["empirical"]
        or not result["partial"]
        or not result["bank"]["passed"]
    ):
        raise ValueError("no qualified speech target")
    target = route(result["sources"])
    if target is None or target != result["eligibleTarget"]:
        raise ValueError("speech route mismatch")
    folder = root / "temporal" / result["binding"]
    if (
        lane.pin(folder / "control.json") != result["control"]
        or lane.read(folder / "control.json") != result["bank"]
        or not verify_bank(root, result["bank"], check)
    ):
        raise ValueError("wrong calibration")
    for tag, row in result["sources"].items():
        check()
        path = folder / tag
        if (
            row["sourceIndex"] != extract["panels"][tag]["index"]
            or lane.pin(path / "keys.npz") != row["addresses"]
        ):
            raise ValueError("source or address mismatch")
        for key, pin in row["folds"].items():
            if lane.pin(path / f"fit-{key}.npz") != pin:
                raise ValueError("speech forecast changed")
        for i, pin in enumerate(row["chunks"]):
            check()
            if lane.pin(path / f"ticks-{i:03}.npz") != pin:
                raise ValueError("tick cache changed")
    return target, result
