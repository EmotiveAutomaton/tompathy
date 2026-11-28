"""TP87 associations of actual channel means with stable components and registered map groups."""

from pathlib import Path

import numpy as np
from day_group_components import DISPLAY, inputs
from rapid_cpu_dispatch import confirmed
from rapid_head_check import bound, read
from scipy.stats import rankdata
from tompathy_engine.packs.trigger import TAG_MAP_V2
from word_table_lane import write

COMPONENT = "180ff5826d13122f17f94383f90ea962e595b8e54c87866a6a7b02b3fd135a7f"


def columns():
    day = Path(".local/day-20261128")
    prior = day / "TP87-components-a"
    if confirmed(prior) != COMPONENT:
        raise ValueError("Different component result")
    c = read(prior / "receipt.json")
    dims = read(bound(prior / "build-a.json", c["buildA"]))["components"]["3"]
    source, tags, _, corr, floor = inputs()
    if source != c["source"] or floor != 3:
        raise ValueError("Different component source")
    area = day / "TP87-channel-inputs-confirm-a"
    prepare = confirmed(area)
    values = read(area / "receipt.json")["source"]
    if values["roster"] != source["roster"] or values["authors"] != len(tags):
        raise ValueError("Author channel and tag rosters differ")
    with np.load(
        bound(area / "author-channel-means.npz", values["privateMeansPin"]),
        allow_pickle=False,
    ) as data:
        channels = data["means"]
    selected = [r for r in dims if r["keptForNaming"]]
    groups = {}
    for tag, group in TAG_MAP_V2.items():
        groups.setdefault(group, []).append(
            DISPLAY.index("acceptance" if tag == "belonging" else tag)
        )
    load = np.array([[r["loadings"][tag] for r in selected] for tag in DISPLAY])
    channel_names = ["SADNESS" if x == "PANIC/GRIEF" else x for x in values["channels"]]
    if channels.shape != (len(tags), 10) or len(set(channel_names)) != 10:
        raise ValueError("Incorrect ten-channel panel")
    s = {
        "componentReceipt": COMPONENT,
        "channelInputsReceipt": prepare,
        "privateMeansPin": values["privateMeansPin"],
        "authors": len(tags),
        "sourceRoster": source["roster"],
    }
    return (
        s,
        tags,
        corr,
        load,
        groups,
        channels,
        channel_names,
        [r["anchor"] for r in selected],
    )


def report(point, votes, denom, channels, labels, boundary):
    rows = {}
    for j, name in enumerate(channels):
        row = {}
        for kind, indices in (
            ("components", range(boundary)),
            ("mapGroups", range(boundary, len(labels))),
        ):
            use = [i for i in indices if np.isfinite(point[j, i])]
            row[kind] = {
                "correlations": {
                    labels[i]: (float(point[j, i]) if i in use else None)
                    for i in indices
                },
                "highest": [],
                "winnerShare": {
                    labels[i]: (
                        float(votes[j, i] / denom[j, kind])
                        if denom[j, kind] and i in use
                        else None
                    )
                    for i in indices
                },
                "usableDraws": denom[j, kind],
            }
            if use:
                peak = max(point[j, i] for i in use)
                row[kind]["highest"] = [
                    labels[i] for i in use if abs(point[j, i] - peak) <= 1e-12
                ]
        rows[name] = row
    return rows


def count(matrix, votes, denom, br):
    for kind, ids in (("components", slice(0, br)), ("mapGroups", slice(br, None))):
        block = matrix[:, ids]
        if block.shape[1] == 0:
            continue
        finite = np.isfinite(block)
        maximum = np.where(finite, block, -np.inf).max(1)
        winners = finite & (np.abs(block - maximum[:, None]) <= 1e-12)
        n = winners.sum(1)
        votes[:, ids] += winners / np.maximum(n[:, None], 1)
        for j in np.where(n > 0)[0]:
            denom[j, kind] += 1


def first(tags, corr, load, groups, ch, names, anchors, check, draws, *, linear=False):
    from collections import Counter

    z = rankdata(tags, axis=0)
    z = (z - z.mean(0)) / z.std(0)
    comp = z @ np.linalg.solve(corr, load)
    g = sorted(groups)
    group_values = (tags - tags.mean(0)) / tags.std(0) if linear else z
    ref = np.column_stack([comp, *[group_values[:, groups[k]].mean(1) for k in g]])
    panel = np.column_stack([ch, np.round(ref, 12)])

    def coefficients(x):
        ranks = rankdata(x, axis=0)
        centered = ranks - ranks.mean(0)
        norm = np.linalg.norm(centered, axis=0)
        normalized = np.divide(
            centered, norm, out=np.full_like(centered, np.nan), where=norm > 0
        )
        return normalized[:, : len(names)].T @ normalized[:, len(names) :]

    point = coefficients(panel)
    votes = np.zeros_like(point)
    valid = Counter()
    rng = np.random.default_rng(23)
    for i in range(draws):
        if i % 25 == 0:
            check()
        sample = rng.integers(len(panel), size=len(panel))
        count(coefficients(panel[sample]), votes, valid, len(anchors))
    return report(point, votes, valid, names, anchors + g, len(anchors))


def run(out, check, *, map_only=False):
    from day_group_links_check import independent

    source, *args = columns()
    if map_only:
        area = Path(".local/day-20261128/TP87-links-a")
        original = confirmed(area)
        if (
            original
            != "249654868a84b28fb7362102690fbcecae49eb5c7e7c0b8a43455c584af965bb"
        ):
            raise ValueError("Original rank-based comparison changed")
        source = {
            **source,
            "originalLinkReceipt": original,
            "groupInput": "standardized linear tag scores",
        }
        args[2] = np.empty((len(args[1]), 0))
        args[6] = []
    write(out / "input.json", source)
    result = []
    for label, fn in (("a", first), ("b", independent)):
        check()
        tables = {
            "authors": source["authors"],
            "draws": 2000,
            "channels": fn(*args, check, 2000, linear=map_only),
        }
        if map_only:
            tables["channels"] = {
                k: {"mapGroups": v["mapGroups"]} for k, v in tables["channels"].items()
            }
        write(out / f"build-{label}.json", tables)
        result.append(tables)
    return source, result
