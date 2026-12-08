"""TP139 event panels. Join original forecasts, saved ordinal marks and five writer traits."""

import csv
import hashlib
from contextlib import chdir
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin

TRAITS = [
    "Openness",
    "Extraversion",
    "Agreeableness",
    "Conscientiousness",
    "Neuroticism",
]
NEEDS = ["Competence", "Respect", "Belonging", "Meaning", "Stress"]


def inputs(week, kind, check, *, writer_split=False):
    import pandas as pd
    from day_need import NEEDS as MARKS
    from rapid_inputs import key
    from rapid_outside import (
        FROZEN,
        GENERATION,
        KEYS,
        SOURCE,
        TP28,
        worry_values,
        writer_traits,
    )
    from tompathy_engine.eval.readers.tp36 import verify_order
    from tompathy_engine.eval.readers.tp39 import saved
    from tompathy_engine.packs.trigger import TAGS
    from week_display_contract import GROUPS

    checked = {}

    def bind(path, expected):
        require_pin(path, expected)
        checked[path.name] = expected
        return path

    receipt = lane.read(bind(FROZEN / "receipt.json", SOURCE))
    raw = bind(GENERATION, receipt["sources"]["envent"]["files"]["generation"])
    columns = ["text_id", "prolific_id", *(k for pair in KEYS.values() for k in pair)]
    frame = pd.read_csv(
        raw,
        sep="\t",
        quoting=csv.QUOTE_NONE,
        dtype=str,
        usecols=columns,
        keep_default_na=False,
    )
    with np.load(
        saved(FROZEN, "envent-profile-forecasts.npz", receipt), allow_pickle=False
    ) as d:
        ids = d["ids"].astype(str)
    if (
        len(frame) != 6600
        or set(ids) != set(frame.text_id)
        or frame.prolific_id.eq("").any()
    ):
        raise ValueError("Event source roster differs")
    ordered = frame.set_index("text_id", verify_integrity=True).loc[ids].reset_index()
    owners, person = np.unique(ordered.prolific_id.to_numpy(str), return_inverse=True)
    traits, census = writer_traits(ordered, owners)
    traits = traits[:, [4, 0, 1, 2, 3]]
    traits[:, 4] = 8 - traits[:, 4]
    carry = week / "copies/carry"
    pins = lane.read(carry / "manifest.json")["files"]
    opaque = np.load(
        bind(carry / "envent-ids.npy", pins["envent-ids.npy"]), allow_pickle=False
    )
    index = {key("envent", i): j for j, i in enumerate(ids)}
    if (
        set(index) != set(opaque.tolist())
        or len(owners) != 2379
        or len(set(opaque)) != 6600
    ):
        raise ValueError("Saved event keys or writer partitions differ")
    ix = np.asarray([index[i] for i in opaque], dtype=int)
    with np.load(
        bind(carry / "envent-mark.npz", pins["envent-mark.npz"]), allow_pickle=False
    ) as d:
        x, codes, original_writers = d["x"], d["mark"][:, 0], d["writer"]
    person = person[ix]
    if (
        len(set(zip(original_writers.tolist(), person.tolist()))) != 2379
        or len(set(original_writers)) != 2379
    ):
        raise ValueError("Two writer partitions disagree")
    check()
    if kind == "W":
        source = week / "copies/key-timing.json"
        meta = lane.read(source)
        with np.load(
            bind(source.parent / meta["file"], meta["pin"]), allow_pickle=False
        ) as d:
            if not np.array_equal(d["enventIds"], opaque):
                raise ValueError("Second reader order differs")
            codes = d["enventWNeed"][:, 0]
    worry = worry_values(frame, ids)[ix]
    if kind in ("tags", "topic-tags"):
        root = Path(".local/nine-channel/tp28-a")
        receipt = lane.read(bind(root / "receipt.json", TP28))
        path = saved(root, "envent/scores.npz", receipt)
        verify_order(path, ids)
        with np.load(path, allow_pickle=False) as d:
            scores = d["scores"][ix]
        if scores.shape != (6600, 19) or not np.isfinite(scores).all():
            raise ValueError("Incomplete tag scores")
        # Average the probabilities of the tags assigned to each published need.
        columns = [
            scores[:, [TAGS.index(t) for t in GROUPS[group]]].mean(axis=1)
            for group in NEEDS[:4]
        ]
        marks = scores if kind == "topic-tags" else np.column_stack([*columns, worry])
        usable = len(marks)
    else:
        need_names = list(MARKS)
        if not np.isin(codes, range(-1, len(need_names))).all():
            raise ValueError("Unknown need code")
        keep = (codes >= 0) & (codes != need_names.index("none"))
        marks = np.column_stack(
            [*(codes == need_names.index(n.lower()) for n in NEEDS[:4]), worry]
        )
        marks[~keep, :4] = np.nan
        usable = int(keep.sum())
    return (
        x,
        person,
        traits,
        marks,
        {
            "people": len(owners),
            **(
                {
                    "halves": np.asarray(
                        [
                            hashlib.sha256(s.encode("utf8")).digest()[-1] % 2
                            for s in owners
                        ]
                    )
                }
                if writer_split
                else {}
            ),
            "texts": len(ids),
            "usableNeedRows": usable,
            "traitItemCounts": census,
            "sourcePins": checked,
            "worrySource": "Q34 archived worry forecasts; same ordered event IDs",
        },
    )


def assignment_shuffles(week, check):
    """Continue the unique eligible direct assignment in the original second writer half."""
    from itertools import permutations

    import op_trait_need as op

    parent = week / "cards/TP153-TP139-events-tags/result.json"
    full = week / "cards/TP139-events-tags/result.json"
    saved = lane.read(parent)
    require_pin(full, saved["parentPin"])
    require_pin(Path(op.__file__), saved["operatorPin"])
    test = lane.read(week / "week41/selftests/trait_need.json")
    if not test["passed"] or test["sha256"] != saved["operatorPin"]:
        raise ValueError("Source operator differs")
    half = saved["halves"][1]
    (row,) = [
        r for r in half["rows"] if r["route"] == "direct" and r["key"] == "assignment"
    ]
    if half["half"] != 1 or row["shuffle"] != {"met": 10, "n": 200}:
        raise ValueError("The named half does not match the registered continuation")
    with chdir(week.parent.parent):
        x, person, traits, marks, census = inputs(
            week, "tags", check, writer_split=True
        )
    if census["sourcePins"] != lane.read(full)["sourcePins"]:
        raise ValueError("Event inputs changed")
    keep = census["halves"] == 1
    mask = keep[person]
    population = traits[keep]
    n = len(population)
    if (n, int(mask.sum())) != (half["people"], half["texts"]) or not np.isfinite(
        x[mask]
    ).all():
        raise ValueError("Original event half differs")
    ids = np.unique(person[mask], return_inverse=True)[1]
    # The first return from _direct_shares uses all texts, independently of the odd/even selector.
    shares, _, _ = op._direct_shares(ids, n, marks[mask], np.zeros(len(ids), bool))
    cells = op._Cells(shares, np.ones((1, n)))
    assigns = np.array(list(permutations(range(5))))
    signs = [1.0] * 5
    scores = op._assign_scores(cells.point(population), assigns, signs)
    assert tuple(assigns[0]) == tuple(range(5))
    if not np.isclose(scores[0], row["estimate"], rtol=0, atol=1e-12):
        raise ValueError("Saved assignment score differs")
    rng = np.random.default_rng([41, 3])
    perm = np.stack([rng.permutation(n) for _ in range(200)])
    reference = op._assign_scores(cells.perm(population, perm), assigns, signs)[:, 0]
    _, band = op._pi(reference)
    rng = np.random.default_rng([41, 4])
    for _ in range(200):
        rng.permutation(n)
    passes = 0
    for _ in range(200):
        check()
        s = op._assign_scores(
            cells.point(population[rng.permutation(n)]), assigns, signs
        )
        info = {
            "assignment": {
                "n_assign": len(s),
                "essay_score": float(s[0]),
                "band_hi": band,
                "essay_rank": int(1 + (s > s[0] + 1e-12).sum()),
            }
        }
        passes += int(op._met_core(info, "assignment"))
    return {
        "parentPin": lane.pin(parent),
        "operatorPin": saved["operatorPin"],
        "people": n,
        "texts": int(mask.sum()),
        "original": 10,
        "second": passes,
        "combined": 10 + passes,
        "combinedDraws": 400,
        "estimate": row["estimate"],
        "interval": [row["lo"], row["hi"]],
        "bandHi": band,
        "limit": "This is the direct five-pair assignment in the second writer half only. The full-cohort diagonal missed.",
    }


def replicate(week, name, check):
    import op_trait_need as op

    parent_name = name.removeprefix("TP153-")
    kind = parent_name.removeprefix("TP139-events-")
    parent = week / "cards" / parent_name / "result.json"
    saved = lane.read(parent)
    test = lane.read(week / "week41/selftests/trait_need.json")
    require_pin(Path(op.__file__), saved["operatorPin"])
    if not test["passed"] or test["sha256"] != saved["operatorPin"]:
        raise ValueError("Source operator differs")
    eligible = [
        (route, key)
        for route, v in saved["routes"].items()
        for key, rule in v["verdicts"].items()
        if rule["verdict"] == "met"
    ]
    if not eligible:
        raise ValueError("No eligible parent result")
    with chdir(week.parent.parent):
        x, person, traits, marks, census = inputs(week, kind, check, writer_split=True)
    if census["sourcePins"] != saved["sourcePins"]:
        raise ValueError("Different event source")
    output = []
    for half in (0, 1):
        check()
        keep = census["halves"] == half
        mask = keep[person]
        local = np.unique(person[mask], return_inverse=True)[1]
        result = op.run(
            x[mask],
            local,
            traits[keep],
            marks=marks[mask],
            k=16,
            direct=True,
            pairing=(0, 1, 2, 3, 4),
            seed=41,
            trait_names=TRAITS,
            need_names=NEEDS,
        )
        if result["void"]:
            output.append(
                {
                    "half": half,
                    "people": int(keep.sum()),
                    "texts": int(mask.sum()),
                    "void": True,
                    "reason": result["reason"],
                    "rows": [],
                }
            )
            continue
        rows = []
        for route, key in eligible:
            table = result[route]
            if key == "assignment":
                z = table["assignment"]
                est, lo, hi = (z[f] for f in ("essay_score", "score_lo", "score_hi"))
            elif key.startswith("pair_"):
                z = table["release5"][int(key.split("_")[1])]
                est, lo, hi = (z[f] for f in ("estimate", "lower", "upper"))
            else:
                raise ValueError("Unexpected eligible parent comparison")
            rows.append(
                {
                    "route": route,
                    "key": key,
                    "estimate": est,
                    "lo": lo,
                    "hi": hi,
                    "shuffle": table["shuffles"][key],
                    "verdict": op.verdict(result, key, route=route),
                }
            )
        output.append(
            {
                "half": half,
                "people": int(keep.sum()),
                "texts": int(mask.sum()),
                "void": False,
                "rows": rows,
            }
        )
    return {
        "parentPin": lane.pin(parent),
        "operatorPin": test["sha256"],
        "halves": output,
        "split": "Low bit of SHA-256 of the original UTF-8 writer key.",
        "limit": "Only individual comparisons that passed in the original cohort enter this follow-up. Both pooled diagonal tests missed.",
    }


def measure(week, name, check):
    import op_trait_need as op

    kind = name.removeprefix("TP139-events-")
    if kind not in ("B", "W", "tags"):
        raise ValueError("Unexpected event panel")
    test = lane.read(week / "week41/selftests/trait_need.json")
    require_pin(Path(op.__file__), test["sha256"])
    if not test["passed"]:
        raise ValueError("Trait operator failed its selftest")
    with chdir(week.parent.parent):
        x, person, traits, marks, census = inputs(week, kind, check)
    check()
    result = op.run(
        x,
        person,
        traits,
        marks=marks,
        pairing=(0, 1, 2, 3, 4),
        k=16,
        direct=True,
        seed=41,
        trait_names=TRAITS,
        need_names=NEEDS,
    )
    routes = summarize_routes(op, result)
    check()
    return {
        **census,
        "traits": TRAITS,
        "needs": NEEDS,
        "operatorPin": test["sha256"],
        "void": result["void"],
        "reason": result["reason"],
        "routes": routes,
        "rotationStatus": "Separate TP159 weight rotations outstanding.",
        "limit": "A few feeling-elicited reports per writer provide a limited measure of her usual concerns.",
    }


def summarize_routes(op, result):
    routes = {}
    for route, margin in (("topic", 0.0341), ("direct", 0.0596)):
        panel = result.get(route)
        if panel is None:
            continue
        routes[route] = {
            k: panel[k]
            for k in (
                "n",
                "release5",
                "release25",
                "contrast_all",
                "contrast_all_lo",
                "contrast_all_hi",
                "contrast_all_band_lo",
                "contrast_all_band_hi",
                "assignment",
                "shuffles",
            )
            if k in panel
        }
        routes[route]["verdicts"] = {
            k: op.verdict(result, k, m=margin if k == "diagonal" else None, route=route)
            for k in ("diagonal", "assignment", *(f"pair_{j}" for j in range(5)))
        }
        routes[route]["diagonalMargin"] = margin
    return routes
