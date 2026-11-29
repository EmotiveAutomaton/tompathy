"""Bind both original reader fields to TP82's source-specific channels, authors and draws."""

import numpy as np
from day_cpu import DAY
from day_land_ceilings import verified
from day_need import CHANGE, NEEDS
from day_need_discrimination_inputs import inputs
from rapid_head_check import bound
from word_table_lane import write


def run(out, check):
    from day_mark_cells import measure
    from day_mark_cells_check import measure as independent

    source, panels = inputs(check, both_fields=True)
    tiers = ["unused", "descriptive", "usable"]
    loss_tier = min(
        (source["DX"], source["changeDX"]),
        key=lambda v: tiers.index(v) if v in tiers else -1,
    )
    source.update(
        lossTier=loss_tier,
        needs=list(NEEDS),
        changes=list(CHANGE),
        writerDraws=2000,
        cellFamily=70,
    )
    p, r, _ = verified("TP82-tag-inputs-resume")
    source["keysReceipt"] = p
    work = {}
    for k, (x, tags, word, mark) in panels.items():
        info = r["source"]["panels"][k]
        if (
            info["alignedPanel"] != source["panels"][k]["alignedVectorPin"]
            or info["trainedTagHead"] != source["tagHead"]
        ):
            raise ValueError("Different vector or tag source")
        with np.load(
            bound(
                DAY / "TP82-tag-inputs-resume-a" / (k + "-keys.npz"), info["inputPin"]
            ),
            allow_pickle=False,
        ) as f:
            if not (
                np.array_equal(f["word"], word)
                and np.array_equal(f["tagHeads"], tags)
                and np.array_equal(f["x"], x)
            ):
                raise ValueError("TP82 marks and features differ in report order")
            who, draws = f["writer"], f["draws"]
            if (
                draws.shape != (2000, info["writers"])
                or who.min() != 0
                or who.max() != info["writers"] - 1
            ):
                raise ValueError("Incorrect writer census or resamples")
            work[k] = {
                "x": x,
                "tags": tags,
                "channels": f["channelHeads"],
                "word": word,
                "mark": mark,
                "writer": who,
                "draws": draws,
                "names": info["channels"],
            }
        source["panels"][k].update(
            keyPin=info["inputPin"], writers=info["writers"], channels=info["channels"]
        )
    write(out / "input.json", source)
    builds = []
    for label, fn in (("a", measure), ("b", independent)):
        table = {"DX": source["DX"], "lossTier": loss_tier, "panels": {}}
        for k, d in work.items():
            for view in ("word", "wordAndWriter") if k == "ed" else ("word",):
                check()
                sub = fn(d, view == "wordAndWriter", source["DX"], loss_tier, check)
                table["panels"][k + "/" + view] = sub
                write(out / f"{k}-{view}-{label}.json", sub)
        write(out / f"build-{label}.json", table)
        builds.append(table)
    return source, builds
