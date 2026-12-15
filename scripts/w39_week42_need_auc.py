"""TP181, original within-feeling TP88 discrimination on the complete event panel."""

import hashlib
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week41_plain import event_plain_rows
from w39_week42_lead import margins
from w39_week42_parent_pairs import signed
from w39_week42_topup_audit_features import SOURCE_CAL
from w39_week42_topup_lag import operator

PARENT = "6c1d740bd2122f5e30a3c75de3bdaad7e4ec0ff45aa08dc1eedfce44e44ea943"


def clear(x, plain, keys):
    """Fit nuisance coefficients on other writers and return held-out residuals."""
    people, ix = np.unique(keys, return_inverse=True)
    order = sorted(
        range(len(people)),
        key=lambda i: hashlib.sha256(("R42:TP88:fold:" + people[i]).encode()).digest(),
    )
    folds = np.zeros(len(people), int)
    folds[order] = np.arange(len(people)) % 5
    folds = folds[ix]
    x = np.asarray(x, dtype=float)
    out = np.empty_like(x)
    for f in range(5):
        te = folds == f
        tr = ~te
        avg, sd = plain[tr].mean(0), plain[tr].std(0)
        if np.any(sd <= 0):
            raise ValueError("Unidentified text control")
        design = (plain - avg) / sd
        mean = x[tr].mean(0)
        beta = np.linalg.solve(
            design[tr].T @ design[tr] + np.eye(plain.shape[1]),
            design[tr].T @ (x[tr] - mean),
        )
        out[te] = x[te] - mean - design[te] @ beta
    return out


FIRST_CODE = "d0967f2c0267b52321bef4b07f305080e4c6dd5ce77b0a9f9dcba5a3d3a1ebc8"


def need_code(need, mapping):
    # The original layout uses enumeration over this ordered dictionary.
    return list(mapping).index(need)


def measure(week, check):
    import gzip
    import json

    import pandas as pd
    from day_need import NEEDS
    from day_need_discrimination import layout, ranks
    from day_need_discrimination import measure as summarize
    from day_need_discrimination_inputs import positions
    from rapid_inputs import key
    from rapid_nulls import heads
    from tompathy_engine.eval.readers.tp39 import saved
    from tompathy_engine.packs.trigger import TAG_MAP_V2, TAGS

    repo = week.parents[1]
    original = repo / "engine/validation/readers-tp88-discrimination-2026-11.json"
    require_pin(original, PARENT)
    parent = lane.read(original)
    source = parent["source"]
    if source["DX"] != "usable":
        raise ValueError("Original need gate not usable")
    census = week / "cards/TP181-class/result.json"
    row = next(
        r for r in lane.read(census)["rows"] if r["study"] == "TP88-discrimination"
    )
    require_pin(repo / row["originalReport"], row["originalReportPin"])
    cal = repo / "docs/exchange/r42/block-06/results/TP160-events.json"
    require_pin(cal, SOURCE_CAL)
    m, mc, _ = margins(lane.read(cal)["aggregate"]["calibration"])
    raw = week.parent / "day-20261128/TP83-a/envent-raw.npz"
    require_pin(raw, source["panels"]["envent"]["alignedVectorPin"])
    marks = week.parent / "day-20261128/TP88-agreement-confirm-a/need-marks.npz"
    require_pin(marks, source["markPanel"])
    fr = week.parent / "nine-channel/tp30-frozen-a"
    require_pin(
        fr / "receipt.json",
        lane.read(week.parent / "day-20261128/TP83-a/receipt.json")["source"][
            "sourcePins"
        ]["original"],
    )
    order = saved(fr, "envent-profile-forecasts.npz", lane.read(fr / "receipt.json"))
    with np.load(order, allow_pickle=False) as f:
        native = f["ids"].astype(str)
    manifest = week.parent / "rapid-20261127/inputs/inputs.json"
    reg = manifest.parent.parent / "registration.json"
    require_pin(manifest, lane.read(reg)["inputManifest"])
    text = manifest.parent / "envent.jsonl.gz"
    require_pin(text, lane.read(manifest)["files"][text.name])
    with gzip.open(text, "rt", encoding="utf-8") as f:
        ix = positions(
            [key("envent", k) for k in native], [json.loads(line)["id"] for line in f]
        )
    archive = week / "copies/events.npz"
    require_pin(archive, lane.read(archive.with_suffix(".json"))["pin"])
    with (
        np.load(raw, allow_pickle=False) as a,
        np.load(marks, allow_pickle=False) as t,
        np.load(archive, allow_pickle=False) as e,
    ):
        x, tag, word, who = (a[k] for k in ("x", "tagWeights", "word", "writer"))
        lookup = {k: i for i, k in enumerate(e["id"])}
        r = np.array([lookup[lane.string_pin("R37:23:envent:" + k)] for k in native])
        if (
            not np.array_equal(word, t["enventWord"][ix])
            or not np.array_equal(word, e["emotion"][r])
            or not t["enventBSelected"].all()
        ):
            raise ValueError("Different reports")
        writers = e["writer"][r]
        validwriters = len(set(writers))
        if (
            validwriters != 2379
            or len(set(zip(who, writers, strict=True))) != validwriters
        ):
            raise ValueError("Different writers")
        y = t["enventB"][ix, 0]
        plain = event_plain_rows(week, e["id"])[0][r]
        w = signed(e["W"])[r]
    use = y >= 0
    if len(x) != 6600 or int(use.sum()) != 6597 or not np.isfinite(plain).all():
        raise ValueError("Changed valid reports")
    g = [
        np.array([i for i, t in enumerate(TAGS) if TAG_MAP_V2.get(t) == k])
        for k in ["N1", "N2", "N3", "N4", "N6"]
    ]
    g.extend([[TAGS.index("savings")], [TAGS.index("romance")]])
    x = x.astype(float)
    adj = clear(x, plain, writers)
    strata, cells = layout(y[use], word[use], 200)
    op = operator(week)
    root = week / "cards/TP181-TP88-events/rotations"
    root.mkdir(parents=True, exist_ok=True)
    binding = {
        "original": PARENT,
        "inputs": source["panels"]["envent"]["alignedVectorPin"],
        "marks": lane.pin(marks),
        "events": lane.pin(archive),
        "text": lane.pin(text),
        "code": lane.pin(Path(__file__)),
        "calibration": SOURCE_CAL,
        "class": lane.pin(census),
        "operator": lane.pin(Path(op.__file__)),
    }
    code = binding["code"]
    if (root / "binding.json").exists() and lane.read(root / "binding.json")["code"] == FIRST_CODE:
        binding["code"] = FIRST_CODE
        if not all((root / f"{i}.json").is_file() for i in range(1001)):
            raise ValueError("Incomplete original TP88 orientation bank")
    if (root / "binding.json").exists() and lane.read(root / "binding.json") != binding:
        raise ValueError("Changed orientation binding")
    if not (root / "binding.json").exists():
        lane.write(root / "binding.json", binding)
    names = [
        "competence",
        "meaning",
        "belonging",
        "respect",
        "body",
        "savings",
        "romance",
    ]

    def scores(mat, weights, sd):
        z = mat @ weights.T / sd
        return np.column_stack([z[:, idx].mean(1) for idx in g])

    sd = (x @ tag.T).std(0)
    original_scores = scores(x, tag, sd)
    original_points = ranks(original_scores[use], strata, cells)
    prior = parent["tables"]["panels"]["envent"]
    maxdelta = max(
        abs(original_points[k][names.index(label)] - c["auc"])
        for k, z in prior.items()
        for label, c in z["scores"].items()
    )

    def restore(i):
        p = root / (str(i + 1) + ".json")
        if p.exists():
            old = lane.read(p)
            if old["orientation"] != i or old["pin"] != lane.string_pin(
                json.dumps([binding, i, old["rows"]], sort_keys=True)
            ):
                raise ValueError("Changed orientation")
            return {k: np.array(a) for k, a in old["rows"].items()}
        weights = tag if i < 0 else heads(tag, "TP88", "rot", i)
        scale = sd if i < 0 else (x @ weights.T).std(0)
        z = ranks(scores(adj, weights, scale)[use], strata, cells)
        rows = {k: a.tolist() for k, a in z.items()}
        lane.write(
            p,
            {
                "orientation": i,
                "rows": rows,
                "pin": lane.string_pin(json.dumps([binding, i, rows], sort_keys=True)),
            },
        )
        return z

    final = summarize(
        x,
        tag,
        word,
        y,
        check,
        lambda i, _: (
            lane.write(root.parent / "progress.json", {"rows": i + 2, "total": 1001})
            if i < 0 or (i + 2) % 25 == 0 or i == 999
            else None
        ),
        restored=restore,
    )
    if any(
        (z["named"], z["pairs"]) != (prior[k]["named"], prior[k]["pairs"])
        for k, z in final.items()
    ):
        raise ValueError("Different pair counts")
    paired = (
        pd.DataFrame({"B": plain[use, 1], "W": w[use]}).groupby(writers[use]).mean()
    )
    rel = float(paired.corr().iloc[0, 1])
    if not 0 < rel <= 1 or not np.isfinite(w[use]).all():
        raise ValueError("Undefined agreement")
    predictions = {}
    for k in cells:
        col = {"money": "savings"}.get(k, k)
        if col not in names:
            continue
        z = op.run(
            (y[use] == need_code(k, NEEDS)).astype(float),
            original_scores[use, names.index(col), None],
            plain[use],
            group=writers[use],
            n_folds=5,
            B=2000,
            n_shuffle=200,
            seed=0,
            rel_b=[1.0, rel],
            score_names=[k],
        )
        predictions[k] = {"fit": z, "word": op.word(z, m, mc)}
    return {
        "panels": final,
        "predictive": predictions,
        "agreement": rel,
        "sourceMargins": [m, mc],
        "maxReplayDifference": float(maxdelta),
        "writers": len(paired),
        "reports": 6597,
        "pins": {**binding, "predictionCode":code},
        "rotations": 1000,
        "limit": "One panel of the original audit. B supplied the need target and the signed pleasantness control. Within-feeling AUCs are separate from the descriptive full-source prediction comparison. Chat still awaits the paired B reading.",
    }
