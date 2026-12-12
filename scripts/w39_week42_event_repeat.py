"""TP169's second 200 whole-writer shuffles for two descriptive event increments."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_event import FEATURES, RATINGS
from w39_week42_cards import qualified
from w39_week42_event_plain import event_plain_rows, half_mask

PARENT = "TP168-TP163-TP95"
PARENT_PIN = "48c7c944a495db7862fbb0737895a1c421e8b3107abc421f32f66541d62e3737"
UNIT = "TP169-TP168-TP95-adds"
FIELD = "self_responsblt"


def adds_draws(op, target, reading, plain, people, *, skip, count, bootstrap, check):
    """Continue the packet operator's grouped shuffle stream for its one-score increment."""
    y = np.asarray(target, float).reshape(-1, 1)
    a = np.asarray(reading, float).reshape(-1, 1)
    x = np.asarray(plain, float)
    _, ids = np.unique(people, return_inverse=True)
    groups = int(ids.max()) + 1
    members = [np.flatnonzero(ids == i) for i in range(groups)]
    group_folds = np.empty(groups, int)
    group_folds[np.random.default_rng([0, 0]).permutation(groups)] = (
        np.arange(groups) % 5
    )
    folds = group_folds[ids]
    baseline = op._oof(y, [x], folds, 5, 1.0)
    draws = np.random.default_rng([0, 2]).integers(
        0, groups, (min(bootstrap, 200), groups)
    )
    bootstrap_rows = [np.concatenate([members[k] for k in draw]) for draw in draws]
    rng = np.random.default_rng([0, 4])
    for _ in range(skip):
        rng.permutation(groups)
    for _ in range(count):
        check()
        order = np.empty(len(y), int)
        for recipient, donor in enumerate(rng.permutation(groups)):
            rows, source = members[recipient], members[donor]
            order[rows] = source[np.arange(len(rows)) % len(source)]
        shuffled = a[order]
        together = op._oof(y, [shuffled, x], folds, 5, 1.0)
        # The adds column depends only on the plain and joint forecasts. The operator's
        # correlation, zero-variance convention and interval routines remain authoritative.
        _, est, _, _, _ = op._stats(
            y, baseline, baseline, together, None, None, None, True
        )
        if est[0, 1] <= 0:
            yield False
            continue
        _, est, boot, _, _ = op._stats(
            y, baseline, baseline, together, bootstrap_rows, None, None, True
        )
        yield bool(op._met(op._tri(est[0, 1], boot[:, 0, 1])))


def measure(week, check):
    op = qualified(week, "lead")
    base = week / "cards" / PARENT
    require_pin(base / "result.json", PARENT_PIN)
    parent = lane.read(base / "result.json")["halves"]["1"]
    pins = parent["pins"]
    require_pin(Path(op.__file__), pins["operator"])
    source = week / "copies/events.npz"
    require_pin(source, pins["events"])
    with np.load(source, allow_pickle=False) as data:
        ids, people = data["id"], data["writer"]
        y = data["Y"][:, RATINGS.index(FIELD)]
        readers = {role: data[role][:, FEATURES.index(FIELD)] for role in ("B", "W")}
    x, source_path = event_plain_rows(week, ids.tolist())
    require_pin(source_path, pins["lengthSource"])
    half = half_mask(people, 1)
    results = {}
    for role, reading in readers.items():
        key = role + "-" + FIELD
        original_path = base / "half-1" / (key + "-signed.json")
        original = lane.read(original_path)
        first = original["result"]
        if (
            original["binding"]
            != {
                "pins": pins,
                "reader": role,
                "field": FIELD,
                "form": "signed",
                "half": 1,
            }
            or first != parent["pairs"][key]["forms"]["signed"]
        ):
            raise ValueError("The source binding or saved first batch differs")
        old = first["shuffles"]
        kept = half & np.isfinite(y) & np.isfinite(reading)
        if (
            old["n"] != 200
            or not 10 <= old["adds"] <= 20
            or kept.sum() != first["counts"]["n"]
        ):
            raise ValueError("The original form does not qualify for a second batch")
        dest = week / "cards" / UNIT / (role + "-second.json")
        binding = {
            "parent": PARENT_PIN,
            "firstForm": lane.pin(original_path),
            "reader": role,
        }
        done = []
        if dest.exists():
            saved = lane.read(dest)
            done = saved["passes"]
            if (
                saved["binding"] != binding
                or len(done) > 200
                or not all(type(b) is bool for b in done)
            ):
                raise ValueError("Invalid second-batch checkpoint")
        for passed in adds_draws(
            op,
            y[kept],
            reading[kept],
            x[kept],
            people[kept],
            skip=200 + len(done),
            count=200 - len(done),
            bootstrap=first["counts"]["B"],
            check=check,
        ):
            done.append(passed)
            lane.write(dest, {"binding": binding, "passes": done})
        combined = old["adds"] + sum(done)
        for_adds = {**first, "shuffles": {**old, "n": 400, "adds": combined}}
        results[role] = {
            "first": old["adds"],
            "second": sum(done),
            "combined": combined,
            "total": 400,
            "increment": first["mean"]["adds"],
            "verdict": op.verdict(for_adds, "adds"),
            "texts": int(kept.sum()),
            "writers": len(np.unique(people[kept])),
            "firstForm": binding["firstForm"],
            "secondCheckpoint": lane.pin(dest),
        }
    return {
        "unit": UNIT,
        "parentPin": PARENT_PIN,
        "operatorPin": pins["operator"],
        "rows": results,
        "method": "Writer half 1, signed plain features and the original fixed folds. The second batch starts after the first 200 donor permutations. Only the descriptive additions for own responsibility entered this check.",
    }
