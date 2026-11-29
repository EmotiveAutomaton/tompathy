"""Transport the saved TP82/84 inputs and both original verdict protocols to the Spark CPU lane."""

import shutil
from pathlib import Path

import numpy as np
import word_table_lane as lane


def prepare(week, check):
    from day_land_ceilings import verified
    from day_loss_need_inputs import panels
    from day_need_discrimination_inputs import inputs
    from rapid_head_check import bound
    from rapid_inputs import key
    from tompathy_engine.eval.readers.tp39 import saved
    from week_pride_inputs import FROZEN, SOURCE

    dest = week / "copies/carry"
    dest.mkdir(exist_ok=True, parents=True)
    day = week.parent / "day-20261128"
    summary, markpanels = inputs(check, both_fields=True)
    keys, rec, _ = verified("TP82-tag-inputs-resume")
    base, losspanels = panels(check, full_roster=True)
    pre, rosters, census = verified("TP84-mark-rosters-late")
    orig = lane.read(day / "TP84-marks-late-a/input.json")
    if orig["outcomes"] != base or orig["rosters"] != pre:
        raise ValueError("TP84 source binding differs from its saved first build")
    source = {
        "keys": keys,
        "rosters": pre,
        "census": census,
        "TP84": orig,
        "need": summary,
        "panels": {},
    }
    tier = min(
        (summary["DX"], summary["changeDX"]),
        key=("unused", "descriptive", "usable").index,
    )
    original = lane.read(bound(FROZEN / "receipt.json", SOURCE))
    for panel in ("ed", "envent"):
        check()
        info = rec["source"]["panels"][panel]
        x, tag, word, mark = markpanels[panel]
        with np.load(
            bound(
                day / "TP82-tag-inputs-resume-a" / (panel + "-keys.npz"),
                info["inputPin"],
            )
        ) as d:
            if not all(
                np.array_equal(u, d[k])
                for u, k in ((x, "x"), (tag, "tagHeads"), (word, "word"))
            ):
                raise ValueError("TP82 source order differs")
            np.savez_compressed(
                dest / (panel + "-mark.npz"),
                x=x,
                tags=tag,
                word=word,
                mark=mark,
                writer=d["writer"],
                channels=d["channelHeads"],
                draws=d["draws"],
                scores=d["channelOutputs"],
            )
        take = rosters["source"]["panels"][panel]
        before = day / "TP84-mark-rosters-late-a" / (panel + "-loss-rosters.npz")
        old = losspanels[panel]
        if base["panels"][panel]["keys"] != take["keyPin"]:
            raise ValueError("TP84 roster keys differ")
        shutil.copyfile(
            bound(before, take["artifact"]), dest / (panel + "-loss-rosters.npz")
        )
        np.savez_compressed(
            dest / (panel + "-loss.npz"),
            **{k: v for k, v in old.items() if v is not None},
        )
        source["panels"][panel] = {
            "channels": info["channels"],
            "DX": summary["DX"],
            "lossTier": tier,
        }
        with np.load(
            saved(FROZEN, panel + "-profile-forecasts.npz", original),
            allow_pickle=False,
        ) as f:
            ids = np.array([key(panel, k) for k in f["ids"].astype(str)])
            if len(np.unique(ids)) != len(x):
                raise ValueError("Profile source identifiers differ")
            np.save(dest / (panel + "-ids.npy"), ids, allow_pickle=False)
    failed = day / "TP84-marks-late-a"
    for p in [failed / "build-a.json", *sorted(failed.glob("*-b.json"))]:
        shutil.copyfile(p, dest / p.name)
    lane.write(
        dest / "manifest.json",
        {
            "source": source,
            "files": {
                p.name: lane.pin(p)
                for p in sorted(dest.iterdir())
                if p.name != "manifest.json" and p.is_file()
            },
        },
    )


def differences(a, b):
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() != b.keys() or any(differences(v, b[k]) for k, v in a.items())
    if isinstance(a, list) and isinstance(b, list):
        return len(a) != len(b) or any(differences(x, y) for x, y in zip(a, b))
    if isinstance(a, (float, int)) and isinstance(b, (float, int)):
        return abs(a - b) > 0.001
    return a != b


def load(week):
    folder = week / "copies/carry"
    record = lane.read(folder / "manifest.json")
    for name, h in record["files"].items():
        if Path(name).name != name or lane.pin(folder / name) != h:
            raise ValueError("Changed carried input")
    return folder, record["source"]


def run(week, card, check):
    from day_mark_cells import measure
    from day_mark_cells_check import measure as second

    folder, meta = load(week)
    out = week / "cards" / card
    out.mkdir(parents=True, exist_ok=True)
    counts = {}
    if card == "TP84":
        from w39_loss_comparison import compare

        first = lane.read(folder / "build-a.json")
        other = compare(out, folder, meta["TP84"], meta["census"], check)
        counts = {
            p: v["reports"] for p, v in meta["TP84"]["outcomes"]["panels"].items()
        }
    else:
        first, other = {}, {}
        for panel in ("ed", "envent"):
            with np.load(folder / (panel + "-mark.npz"), allow_pickle=False) as f:
                d = dict(f)
            info = meta["panels"][panel]
            d["names"] = info["channels"]
            counts[panel] = {
                "texts": len(d["x"]),
                "writers": len(np.unique(d["writer"])),
            }
            for fit, store_, label in ((measure, first, "a"), (second, other, "b")):
                for view in ("word", "wordAndWriter") if panel == "ed" else ("word",):
                    check()
                    part = out / (panel + "-" + view + "-" + label + ".json")
                    if not part.exists():
                        lane.write(
                            part,
                            fit(
                                d,
                                view == "wordAndWriter",
                                info["DX"],
                                info["lossTier"],
                                check,
                            ),
                        )
                    store_[panel + "/" + view] = lane.read(part)
    if differences(first, other):
        raise ValueError("Independent carried calculations disagree")
    return {
        "card": card,
        "counts": counts,
        "control": {"secondBuildAgreed": True},
        "tables": first,
        "limit": "The reader-marked groups inherit the reliability and missingness of the original need marks.",
    }
