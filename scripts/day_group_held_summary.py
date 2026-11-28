"""File-ready topic-held TP87 tables from both independently saved control banks."""

import numpy as np
from day_group_held import DAY
from day_land_ceilings import verified
from rapid_content import CHANNEL, PRIDE
from rapid_group_return import DISPLAY, cell
from rapid_head_check import HEAD, bound, read
from rapid_worry_repeat import WEEK
from tompathy_engine.eval.readers.tp30 import CHANNELS
from tompathy_engine.packs.trigger import TAG_MAP_V2
from word_table_lane import write


def controls(folder, manifest, key, check):
    count = 1000

    def stats(family, i):
        name = f"{key}-{family}-{i:04d}.npz"
        with np.load(bound(folder / name, manifest[name]), allow_pickle=False) as f:
            v = f["stats"]
            if v.shape != (101, 2, 23) or not np.isfinite(v).all():
                raise ValueError("Incomplete TP87 orientation")
            return v, f["corr"] if family == "trained" else None

    trained, corr = stats("trained", 0)
    banks = {}
    for fam in ("iso", "rot"):
        bank = np.empty((count, *trained.shape))
        for i in range(count):
            if i % 25 == 0:
                check()
            bank[i], _ = stats(fam, i)
        banks[fam] = bank
    return trained, corr, banks


def verdict(result):
    r = result["groups"]["map"]["rot"]
    gap = r["marginAboveBand"]
    if r["nearBar"] or gap["interval"][0] <= 0 <= gap["interval"][1]:
        return "unresolved"
    return (
        "above the rotated band" if gap["value"] > 0 else "at or below the rotated band"
    )


def run(out, check):
    from day_group_components import first as fit
    from day_group_components_check import independent as match
    from day_group_held_summary_check import cell_check
    from day_group_held_summary_check import verdict as decide
    from day_group_links import first as links
    from day_group_links_check import independent as other_links

    card = "TP87-held-controls"
    bank_source, rec, counts = verified(card)
    folder = DAY / (card + "-a")
    src = rec["source"]
    prep, r, _ = verified("TP87-held-inputs")
    if (prep, src["k"], src["controlSeedCard"], counts["pairedSets"]) != (
        src["inputs"],
        100,
        "TP87",
        2001,
    ):
        raise ValueError("Unexpected held controls or source")
    manifest = read(
        bound(folder / "orientation-manifest.json", src["orientationManifest"])
    )
    if set(manifest) != {
        f"{k}-{fam}-{j:04d}.npz"
        for k in ("a", "b")
        for fam, size in (("trained", 1), ("rot", 1000), ("iso", 1000))
        for j in range(size)
    }:
        raise ValueError("Incomplete held orientation manifest")
    if src["privateMeansPin"] != r["source"]["privateMeansPin"]:
        raise ValueError("Different held-author means")
    with np.load(
        bound(DAY / "TP87-held-inputs-a/held-author-means.npz", src["privateMeansPin"])
    ) as f:
        x, half = f["x"], f["half"]
    model = WEEK / "TP58-candidate-b/payload/models"
    with np.load(bound(model / "tags.npz", HEAD)) as f:
        tags = x @ f["weights"].T
    with (
        np.load(bound(model / "channels.npz", CHANNEL)) as c,
        np.load(bound(model / "pride.npz", PRIDE)) as p,
    ):
        if not np.array_equal(c["active"], np.arange(9)):
            raise ValueError("Wrong nine-channel head order")
        channels = x @ np.vstack([c["parameters"][:-1].T, p["theta"][:-1]]).T
    names = ["SADNESS" if n == "PANIC/GRIEF" else n for n in [*CHANNELS, "PRIDE"]]
    source = {
        "orientationReceipt": bank_source,
        "inputsReceipt": prep,
        "manifest": src["orientationManifest"],
        "tagHead": HEAD,
        "channelHead": CHANNEL,
        "prideHead": PRIDE,
        "roster": src["roster"],
        "privateMeansPin": src["privateMeansPin"],
        "authors": len(x),
        "halfCounts": np.bincount(half, minlength=2).tolist(),
        "k": 100,
        "setsPerFamily": 1000,
        "groupingDraws": 100,
        "channelDraws": 2000,
    }
    if source["authors"] != 5426 or channels.shape != (5426, 10):
        raise ValueError("Different topic-held author cohort")
    write(out / "input.json", source)
    groups = {}
    for t, g in TAG_MAP_V2.items():
        groups.setdefault(g, []).append(
            DISPLAY.index("acceptance" if t == "belonging" else t)
        )
    built = []
    for key, calculate, components, associations, decision in (
        ("a", cell, fit, links, verdict),
        ("b", cell_check, match, other_links, decide),
    ):
        trained, corr, banks = controls(folder, manifest, key, check)
        result = {}
        for pos, name in enumerate(("full", "firstRemoved")):
            check()
            result[name] = calculate(
                trained[:, pos, :],
                banks["iso"][:, :, pos, :],
                banks["rot"][:, :, pos, :],
            )
        del banks
        result["verdict"] = decision(result["full"])
        floor = result["full"]["floors"]["rot"]["count"]
        result["components"] = components(tags, half, corr, floor, check)
        rows = [
            row
            for row in result["components"]["components"][str(floor)]
            if row["keptForNaming"]
        ]
        labels = [row["anchor"] for row in rows]
        # Distinguish components that happen to have the same strongest tag.
        labels = [
            n if labels.count(n) == 1 else f"{n} ({i + 1})"
            for i, n in enumerate(labels)
        ]
        load = np.array([[row["loadings"][t] for row in rows] for t in DISPLAY])
        result["channels"] = associations(
            tags, corr, load, groups, channels, names, labels, check, 2000, linear=True
        )
        write(out / f"build-{key}.json", result)
        built.append(result)
    return source, built
