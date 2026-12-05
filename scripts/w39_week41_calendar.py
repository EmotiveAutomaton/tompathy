"""Bind relative days to the original opening roster and reproduce its independent chronology."""

import gzip
import json
import os
from datetime import date

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin

JOIN = "064487dc476c28fa177dde22dc16f49a8d193ab1f5b64088d8ffbdbc30171569"
ROSTER = "dd5579d130c2fa4b415e862c17aca6574cc78e7ec460d3c4fc45e542e60277fd"
CAP = "e11fd8c64bc579495271a3d7096fa26a5ed53ed56ab931a5b275e60e3f531785"
PARITY = "a2383b1e704ffb4beb120bfbf550c3fc111a61ab06cba85185aa5d2e3db93a64"
TIMING = "f9c0cce37c87c1a095dae20dda346b3d78c27d6e079ef98cd90206da8a37b134"


def load(week):
    path = week / "week41/inputs/relative-opening-days.npz"
    require_pin(path, TIMING)
    with np.load(path, allow_pickle=False) as arr:
        if set(arr.files) != {"days", "monthStarts"}:
            raise ValueError("Wrong relative calendar schema")
        days, edges = arr["days"], arr["monthStarts"]
    if (
        days.shape != (372842,)
        or edges.shape != (75,)
        or edges[0] != 0
        or np.any(edges[1:] <= edges[:-1])
    ):
        raise ValueError("Invalid relative day/month dimensions")
    return days.astype(np.int64), np.searchsorted(edges, days, side="right") - 1


def uncapped(week, check):
    import rapid_q24b as original

    days, _ = load(week)
    original.check = check
    authors, texts = original.load_inputs()
    require_pin(original.ROSTER, ROSTER)
    groups = [[key for key, _ in group] for group in authors]
    extra = check_order(week, groups, days)
    contents = {key: content for group in authors for key, content in group}
    return [{"id": key, "text": texts[contents[key]]} for key in extra]


def lines(path):
    with gzip.open(path, "rt", encoding="utf8") as stream:
        yield from map(json.loads, stream)


def roster(week):
    p = week.parent / "week-20261122/Q24-roster-a.jsonl.gz"
    require_pin(p, ROSTER)
    return [[row[0] for row in group] for group in lines(p)]


def check_order(week, groups, days):
    capped = week / "copies/blog-order.jsonl.gz"
    parity = week / "leg40/inputs/TP105b-workstation-date-parity.lsb"
    require_pin(capped, CAP)
    require_pin(parity, PARITY)
    caps = {g[0]: g for g in lines(capped)}
    bits = np.unpackbits(
        np.frombuffer(parity.read_bytes(), np.uint8), bitorder="little"
    )
    n = 0
    used = set()
    extra = []
    for group in groups:
        if not group:
            continue
        ordered = sorted(range(len(group)), key=lambda j: (days[n + j], group[j]))
        keys = [group[i] for i in ordered[:200]]
        if keys != caps.get(keys[0]) or keys[0] in used:
            raise ValueError("Opening dates do not reproduce the original cap")
        used.add(keys[0])
        if not np.array_equal(
            bits[n + np.asarray(ordered)], np.arange(len(ordered)) % 2
        ):
            raise ValueError(
                "Opening dates do not reproduce the independently delivered parity mask"
            )
        extra.extend((int(days[n + j]), group[j]) for j in ordered[200:])
        n += len(group)
    if (n, len(used), len(caps), len(extra)) != (372842, 5426, 5426, 68477) or np.any(
        bits[n:]
    ):
        raise ValueError("Calendar and source roster differ")
    return [key for _, key in sorted(extra)]


def prepare(week):
    """Workstation-only preflight. Do not transfer the prepared file in this function."""
    source = week.parent / "week-20261122/Q20-inputs-a/local-joins.jsonl.gz"
    require_pin(source, JOIN)
    groups = roster(week)
    dates = {}
    for row in lines(source):
        if row["qualifies"] and row["opening"]:
            day = date.fromisoformat(row["day"])
            if row["id"] in dates:
                raise ValueError("Duplicate opening")
            dates[row["id"]] = (row["author"], day)
    ordered = []
    ids = set()
    for group in groups:
        if group and len({dates[k][0] for k in group}) != 1:
            raise ValueError("Q24 group crosses original authors")
        ids.update(group)
        ordered.extend(dates[k][1] for k in group)
    if len(ordered) != len(ids) or ids != dates.keys():
        raise ValueError("Calendar join is not one-to-one")
    anchor = min(ordered)
    relative = np.array([(d - anchor).days for d in ordered])
    if int(relative.max()) >= 65536:
        raise ValueError("Day offsets exceed the compact file format")
    days = relative.astype("<u2")
    month_edges = sorted({max(0, (d.replace(day=1) - anchor).days) for d in ordered})
    # Months without a single opening require no stratum.
    months = sorted({(d.year, d.month) for d in ordered})
    month_index = {pair: i for i, pair in enumerate(months)}
    expected = [month_index[(d.year, d.month)] for d in ordered]
    if not np.array_equal(
        np.searchsorted(month_edges, days, side="right") - 1, expected
    ):
        raise ValueError(
            "Relative days do not reproduce every original month assignment"
        )
    extra = check_order(week, groups, days)
    folder = week / "week41/inputs"
    filepath = folder / "relative-opening-days.npz"
    edges = np.asarray(month_edges, dtype="<u2")
    if not filepath.exists():
        tmp = filepath.with_suffix(".partial")
        with tmp.open("xb") as f:
            np.savez_compressed(f, days=days, monthStarts=edges)
        os.replace(tmp, filepath)
    with np.load(filepath, allow_pickle=False) as d:
        if (
            set(d.files) != {"days", "monthStarts"}
            or not np.array_equal(d["days"], days)
            or not np.array_equal(d["monthStarts"], edges)
        ):
            raise ValueError("Saved relative calendar differs")
    return {
        "file": filepath.name,
        "sha256": lane.pin(filepath),
        "bytes": filepath.stat().st_size,
        "openings": len(days),
        "monthStrata": len(edges),
        "matchedParity": len(ordered),
        "matchedCapped": len(days) - len(extra),
        "freshQ76": len(extra),
        "rosterPin": ROSTER,
    }
