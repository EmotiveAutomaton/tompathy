"""Independent part of the registered TP84 mark calculation. Reuse the original completed cells."""

import hashlib

import numpy as np
from day_loss_need_check import table as compute
from day_need import NEEDS
from word_table_lane import read, write


def verdict(cells):
    if any(
        v["difference"] is None or v["standardError"] is None or None in v["interval"]
        for v in cells.values()
    ):
        return "Undecided. Some needs lack a comparison across all assigned words."
    b = cells["belonging"]
    others = [v["difference"] for k, v in cells.items() if k != "belonging"]
    if b["interval"][0] > b["standardError"] and b["difference"] > max(others):
        return "Belonging leads."
    if all(
        -0.20 < v["interval"][0] <= 0 <= v["interval"][1] < 0.20 for v in cells.values()
    ):
        return "Every interval lies within ±0.20 and includes zero. Descriptive."
    return "Undecided."


def subset(d, mask, needs, seed):
    authors, who = np.unique(d["who"][mask], return_inverse=True)
    words, codes = np.unique(d["word"][mask], return_inverse=True)
    n = len(authors)
    if not n:
        return {}, words
    rng = np.random.default_rng(
        int.from_bytes(hashlib.sha256(seed.encode()).digest()[:8], "big")
    )
    args = {k: d[k][mask] for k in ("x", "plain", "intensity") if k in d}
    args.update(
        tags=d["tags"],
        sad=d["sad"],
        word=codes,
        who=who,
        needCodes=needs[mask],
        needLabels=list(NEEDS)[:-1],
        draws=rng.integers(0, n, (2000, n), dtype=np.int32),
    )
    return args, words


def compare(out, folder, registration, census, check):
    scope = registration["DX"]
    base = registration["outcomes"]
    build = "b"
    results = {"useTier": scope, "panels": {}}
    for panel in ("ed", "envent"):
        with np.load(folder / (panel + "-loss.npz"), allow_pickle=False) as arrays:
            d = dict(arrays)
        path = folder / (panel + "-loss-rosters.npz")
        with np.load(path, allow_pickle=False) as f:
            need = f["need"]
            for name in ("assignedLoss", "landedLoss"):
                selected = f[name]
                if (
                    selected.shape != d["word"].shape
                    or selected.sum() != census[panel][name]
                ):
                    raise ValueError("Different loss roster size or ordering")
                masks = {"pooled": selected}
                for code in np.unique(d["word"][selected]):
                    masks["word-" + base["panels"][panel]["words"][code]] = selected & (
                        d["word"] == code
                    )
                for name2, mask in masks.items():
                    check()
                    k = f"{panel}/{name}/{name2}"
                    args, words = subset(d, mask, need, "TP84:marks:" + k)
                    if not args:
                        results["panels"][k] = {"reports": 0}
                        continue
                    if name == "landedLoss" and name2 == "pooled":
                        tag_args = {
                            field: value
                            for field, value in args.items()
                            if field not in ("needCodes", "needLabels")
                        }
                        tag_view = compute(tag_args, check)
                        tag_view.update(
                            reports=int(mask.sum()),
                            writers=int(args["who"].max()) + 1,
                            words=[
                                base["panels"][panel]["words"][code] for code in words
                            ],
                            verdict="Descriptive.",
                        )
                        key = panel + "/landedLoss/tag"
                        results["panels"][key] = tag_view
                        write(
                            out / (key.replace("/", "_") + "-" + build + ".json"),
                            tag_view,
                        )
                    already = folder / (k.replace("/", "_") + "-b.json")
                    if already.exists():
                        results["panels"][k] = read(already)
                        continue
                    t = compute(args, check)
                    t["leaders"].pop("mixed")
                    t.update(
                        reports=int(mask.sum()),
                        writers=int(args["who"].max()) + 1,
                        words=[base["panels"][panel]["words"][code] for code in words],
                    )
                    if (
                        panel == "ed"
                        and name == "assignedLoss"
                        and name2 == "pooled"
                        and scope == "usable"
                    ):
                        t["verdict"] = verdict(t["outcomes"]["perpendicular"]["groups"])
                    else:
                        t["verdict"] = "Descriptive."
                    results["panels"][k] = t
                    write(out / (k.replace("/", "_") + "-" + build + ".json"), t)
    write(out / f"build-{build}.json", results)
    return results
