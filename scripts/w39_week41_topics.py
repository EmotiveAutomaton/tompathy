"""TP141 and TP159 on bound writer ratings and their original frozen forecasts."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_nulls import heads
from scipy.special import expit
from w39_source import SUPPORT, WAVES
from w39_waves import frozen


def margin(rows, k, planted, direction, gain):
    cells = sorted(
        (r for r in rows if int(r["k"]) == k and r["source"] == planted),
        key=lambda r: float(r["size"]),
    )
    cell = next((r for r in cells if float(r[direction + "_met"]) >= 0.8), None)
    return None if cell is None else float(cell[gain])


def writer_means(values, who, mask):
    """Use sorted writer order, including a missing row for an empty half."""
    counts = np.bincount(who[mask], minlength=1 + who.max())
    sums = np.zeros((len(counts), values.shape[1]), dtype=float)
    np.add.at(sums, who[mask], values[mask])
    return np.divide(
        sums, counts[:, None], out=np.full_like(sums, np.nan), where=counts[:, None] > 0
    )


def measure(week, name, check):
    import op_topics_extra as op
    import week_spark as fit

    slug = name.rsplit("-", 1)[1]
    simulation = week / f"cards/TP158-TP141-{slug}/result.json"
    baseline = week / f"cards/TP141-{slug}/result.json"
    proof = lane.read(simulation)
    test = lane.read(week / "week41/selftests/topics_extra.json")
    require_pin(Path(op.__file__), test["sha256"])
    if (
        not test["passed"]
        or proof["operatorPin"] != test["sha256"]
        or proof["peopleInSource"] != {"support": 1104, "waves": 1152}[slug]
    ):
        raise ValueError("Topic comparison or made world is unbound")
    if slug == "waves":
        from w39_leg40_topics import source_panel

        rows, data, who, text_type, y, names, _ = source_panel(week, WAVES, check)
        data["tags"] = expit(data["tagLogits"])
        if (
            len(rows) != 7299
            or len(np.unique(who)) != 1152
            or np.bincount(who).min() < 3
        ):
            raise ValueError("Worry Waves roster or eligibility for 32 topics differs")
        sizes = (32,)
        rating_rule = "The same twelve third-wave concerns and nine emotion ratings as TP117, using its original missing-value and person-mean rules."
        limit = "Topics may capture the writing task. The original input order defines each writer’s odd and even texts, and tag means use only that half for split-half predictions."
    else:
        rows, data = frozen(week, SUPPORT, ("x", "needX", "tags", "tagLogits"), check)
        names = ["competence", "relatedness"]
        _, who = np.unique([r["writer"] for r in rows], return_inverse=True)
        if len(np.unique(who)) != len(rows) or len(rows) != 1104:
            raise ValueError("Need-support must have one text per person")
        y = np.asarray([[float(r["measures"][k]) for k in names] for r in rows])
        if y.shape != (1104, 2) or not np.all((y >= 1) & (y <= 7)):
            raise ValueError("Need-support ratings do not match the released scales")
        text_type = np.zeros(len(rows), int)
        sizes = (8, 16)
        rating_rule = (
            "Released named competence and relatedness indices, one row per writer."
        )
        limit = "A single recalled episode supplies a coarse topic representation of its writer."

    all_rows = np.ones(len(who), dtype=bool)
    grouped_order = np.argsort(who, kind="stable")
    sizes_by_writer = np.bincount(who)
    offset = np.repeat(np.cumsum(sizes_by_writer) - sizes_by_writer, sizes_by_writer)
    odd = np.zeros(len(who), dtype=bool)
    odd[grouped_order] = (np.arange(len(who)) - offset) % 2 == 0

    def tag_blocks(values):
        if slug == "support":
            return {"extra": values[grouped_order]}
        return {
            "extra": writer_means(values, who, all_rows),
            "extra_odd": writer_means(values, who, odd),
            "extra_even": writer_means(values, who, ~odd),
        }

    x = data["x"]
    out = week / "cards" / name
    rotate = name.startswith("TP159-")
    if rotate:
        original = lane.read(baseline)
        if (
            original["madePin"] != lane.pin(simulation)
            or original["operatorPin"] != test["sha256"]
        ):
            raise ValueError("The rotated table is not bound to the real comparison")
        p = fit.MODELS / "tags.npz"
        require_pin(p, lane.read(fit.ROOT / "registration.json")["models"]["tags.npz"])
        with np.load(p, allow_pickle=False) as z:
            weight, bias = z["weights"], z["bias"]
        if not np.allclose(
            data["needX"] @ weight.T + bias, data["tagLogits"], atol=1e-5
        ):
            raise ValueError("Tag encoder and head differ from the saved forecasts")
    tables = {}
    for k in sizes:
        check()
        prefitted = op.prepare(x, who, text_type, k=k, seed=41)
        args = {"k": k, "score_names": names, "prefit": prefitted, "seed": 41}
        margins = {
            "topics_add": margin(proof["rows"], k, "TOPICS", "ta", "med_bme"),
            "extra_adds": margin(proof["rows"], k, "TAGS", "ea", "med_bmt"),
        }
        if not rotate:
            result = op.run(x, who, text_type, y, **tag_blocks(data["tags"]), **args)
            rules = {}
            for score in names:
                rules[score] = {
                    kind: (
                        op.verdict(result, kind, score=score, m=m)
                        if m is not None
                        else {
                            "verdict": "descriptive",
                            "reason": "No planted size cleared four worlds in five.",
                        }
                    )
                    for kind, m in margins.items()
                }
            tables[str(k)] = {
                "counts": result["counts"],
                "void": result["void"],
                "reason": result.get("reason"),
                "topics": result.get("topics"),
                "combined": result.get("combined"),
                "margins": margins,
                "rules": rules,
            }
            continue
        if original["tables"][str(k)]["void"]:
            tables[str(k)] = {
                "void": True,
                "reason": "The original topic comparison was void.",
            }
            continue
        parent = lane.pin(baseline)
        draws = []
        for i in range(200):
            check()
            dest = out / "draws" / f"k{k}-{i:03}.json"
            if not dest.exists():
                rw = heads(weight, name, "rot", i)
                new = expit(data["needX"] @ rw.T + bias)
                sample = op.run(
                    x,
                    who,
                    text_type,
                    y,
                    **tag_blocks(new),
                    B=1,
                    n_perm=1,
                    n_shuffle=0,
                    **args,
                )
                values = {
                    s: {
                        m: sample["combined"][s][m]["est"]
                        for m in ("both_minus_topics", "both_minus_extra")
                    }
                    for s in names
                }
                dest.parent.mkdir(exist_ok=True)
                lane.write(
                    dest, {"parentPin": parent, "draw": i, "k": k, "values": values}
                )
            saved = lane.read(dest)
            if (saved["parentPin"], saved["k"], saved["draw"]) != (parent, k, i):
                raise ValueError("Stale rotated estimate")
            draws.append(saved["values"])
        band = {}
        for s in names:
            band[s] = {}
            for m in ("both_minus_topics", "both_minus_extra"):
                values = np.asarray([d[s][m] for d in draws], float)
                if not np.isfinite(values).all():
                    raise ValueError("Nonfinite rotated topic statistic")
                band[s][m] = np.quantile(values, [0.025, 0.975]).tolist()
        tables[str(k)] = {"draws": len(draws), "bands": band}
    return {
        "source": WAVES if slug == "waves" else "need-support",
        "texts": len(rows),
        "people": len(sizes_by_writer),
        "scoreNames": names,
        "ratingRule": rating_rule,
        "operatorPin": test["sha256"],
        "madePin": lane.pin(simulation),
        "tables": tables,
        **({"parentPin": lane.pin(baseline)} if rotate else {}),
        "limit": limit,
    }
