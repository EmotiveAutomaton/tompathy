"""TP141 and TP159 on bound writer ratings and their original frozen forecasts."""

from contextlib import chdir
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


def event_panel(week, check):
    from rapid_head_check import HEAD
    from w39_event import RATINGS
    from w39_week41_traits import TRAITS, inputs

    with chdir(week.parent.parent):
        x, who, traits, tags, _ = inputs(week, "topic-tags", check)
    carry = week / "copies/carry"
    ids = carry / "envent-ids.npy"
    require_pin(ids, lane.read(carry / "manifest.json")["files"][ids.name])
    ordered = np.load(ids, allow_pickle=False).tolist()
    source = week / "copies/events.npz"
    require_pin(source, lane.read(source.with_suffix(".json"))["pin"])
    with np.load(source, allow_pickle=False) as saved:
        ix = dict(zip(saved["id"].tolist(), range(len(ordered)), strict=True))
        if len(ix) != len(set(ordered)) or len(ix) != 6600:
            raise ValueError("Event keys differ")
        order = [ix[key] for key in ordered]
        ratings = saved["Y"][order]
        original = saved["writer"][order]
        text_type = np.unique(saved["emotion"][order], return_inverse=True)[1]
    if (
        len(np.unique(original)) != 2379
        or len(set(zip(who.tolist(), original.tolist(), strict=True))) != 2379
        or ratings.shape != (6600, len(RATINGS))
    ):
        raise ValueError("Event appraisal order or writer binding differs")
    counts = np.zeros((2379, len(RATINGS)), dtype=int)
    sums = np.zeros_like(counts, dtype=float)
    present = np.isfinite(ratings)
    np.add.at(sums, who, np.where(present, ratings, 0))
    np.add.at(counts, who, present)
    mean = np.divide(sums, counts, out=np.full_like(sums, np.nan), where=counts > 0)
    y = np.column_stack((traits, mean))[who]
    names = TRAITS + RATINGS
    rows = ordered
    event_head = week.parent / "week-20261122/TP58-candidate-b/payload/models/tags.npz"
    require_pin(event_head, HEAD)
    with np.load(event_head, allow_pickle=False) as head:
        logits = x @ head["weights"].T + head["bias"]
    if not np.allclose(expit(logits), tags, atol=1e-5, rtol=0):
        raise ValueError("Nineteen original tag forecasts and their encoder differ")
    data = {"x": x, "tags": tags, "needX": x, "tagLogits": logits}
    return data, who, y, text_type, names, rows, event_head


def story_panel(week, check):
    from w39_week41_story_traits import story_roster

    q, _, full, _, all_who, targets, consistent = story_roster(week)
    job = week / "jobs/Q66"
    info = lane.read(job / "done.json")["sources"]["recalled-stories"]
    if (
        info["sourceReceiptPin"] != lane.pin(q / "receipt.json")
        or info["unit"] != "whole story"
    ):
        raise ValueError("Q66 whole-story binding differs")
    ids = [r["id"] for r in full]
    acc = {k: [] for k in ("x", "tags", "needX", "tagLogits")}
    start = 0
    for file, p in sorted(info["batches"].items()):
        check()
        path = job / "stories/batches" / file
        require_pin(path, p)
        with np.load(path, allow_pickle=False) as z:
            n = len(z["id"])
            if z["id"].tolist() != ids[start : start + n]:
                raise ValueError("Q66 whole-story keys differ")
            for k, chunks in acc.items():
                chunks.append(z[k])
            start += n
    if start != len(full) or start != info["rows"]:
        raise ValueError("Incomplete whole-story vectors")
    selected = consistent[all_who]
    data = {k: np.concatenate(chunks)[selected] for k, chunks in acc.items()}
    if not all(np.isfinite(x).all() for x in data.values()) or not np.allclose(
        data["tags"], expit(data["tagLogits"]), atol=1e-6, rtol=0
    ):
        raise ValueError("Incomplete or inconsistent story measurements")
    who = np.unique(all_who[selected], return_inverse=True)[1]
    y = targets[all_who[selected], None]
    rows = np.asarray(ids)[selected]
    return data, who, y, rows


def measure(week, name, check):
    import op_topics_extra as op
    import week_spark as fit

    slug = name.rsplit("-", 1)[1]
    simulation = week / f"cards/TP158-TP141-{slug}/result.json"
    if slug in ("forum", "talk"):
        simulation = week / f"week41/verified/35/TP158-TP141-{slug}.json"
    if slug == "events":
        # The registered calibration was computed on Spark and returned as an aggregate.
        simulation = week / "week41/verified/13/TP158-TP141-events.json"
        register = (
            week.parent.parent
            / "docs/exchange/r41/block-13/results/TP158-TP141-events.json"
        )
        require_pin(simulation, lane.read(register)["sourceReceiptPin"])
    baseline = week / f"cards/TP141-{slug}/result.json"
    proof = lane.read(simulation)
    test = lane.read(week / "week41/selftests/topics_extra.json")
    require_pin(Path(op.__file__), test["sha256"])
    if (
        not test["passed"]
        or proof["operatorPin"] != test["sha256"]
        or proof["peopleInSource"]
        != {
            "support": 1104,
            "waves": 1152,
            "events": 2379,
            "stories": 2589,
            "negotiation": 2060,
            "forum": 1854,
            "talk": 2948,
        }[slug]
    ):
        raise ValueError("Topic comparison or made world is unbound")
    if slug in ("forum", "talk"):
        from w39_week41_public_topics import source

        data, who, y = source(week, slug, proof, check)
        rows = range(len(who))
        text_type = np.zeros(len(who), int)
        names = ["Award share" if slug == "forum" else "Admin flag"]
        sizes = (32,)
        rating_rule = (
            "The share of direct replies awarded by the opener among authors with at least five replies."
            if slug == "forum"
            else "Stable admin flag among speakers with at least 20 talk-page messages."
        )
        limit = (
            "Forum awards depend on the threads an author chose to enter."
            if slug == "forum"
            else "Applying the original stable-status rule excluded 914 eligible speakers whose admin flag varied."
        )
    elif slug == "events":
        data, who, y, text_type, names, rows, event_head = event_panel(week, check)
        hist = np.bincount(np.bincount(who))
        if {str(i): int(n) for i, n in enumerate(hist) if n} != proof[
            "observedTextsPerPersonHistogram"
        ]:
            raise ValueError(
                "The mixed-length event roster differs from its calibration"
            )
        sizes = (16,)
        rating_rule = "Five original trait scores and 22 within-writer means of available event appraisal ratings. The assigned feeling is the text type."
        limit = "The full roster includes 1,193 one-text writers. Sixteen topics is the smaller calibrated size. The packet does not specify a primary k for this mixed roster, so all estimates are descriptive."
    elif slug == "negotiation":
        from w39_week41_dyads import topic_inputs

        data, who, y, event_head = topic_inputs(week, check)
        size_counts = np.bincount(np.bincount(who))
        histogram = {str(i): int(n) for i, n in enumerate(size_counts) if n}
        if histogram != proof["observedTextsPerPersonHistogram"]:
            raise ValueError("Turn counts differ from constructed calibration")
        rows = range(len(who))
        text_type = np.zeros(len(who), int)
        names = ["Partner's liking", "Partner's satisfaction"]
        sizes = (32,)
        rating_rule = "For each dialogue role use the other side’s liking and satisfaction after that bargain."
        limit = "The release supplies dialogue-local roles. The number of distinct people is unknown. Both partners can occur in different folds, so these estimates are descriptive and do not establish generalization to new people or bargains."
    elif slug == "stories":
        data, who, y, rows = story_panel(week, check)
        if len(rows) != proof["observedTexts"] or len(np.unique(who)) != 2589:
            raise ValueError("Real story panel differs from its calibration")
        names = ["Openness"]
        text_type = np.zeros(len(rows), int)
        sizes = (8, 16)
        rating_rule = (
            "Stable reported Openness across all of each writer’s recalled stories."
        )
        limit = "Most writers supplied one recalled story. Both small topic counts are descriptive because the packet specifies no primary count for this mixed roster."
    elif slug == "waves":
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

    grid = name.startswith("TP155-")
    if grid:
        sizes = (8,) if slug == "events" else (8, 16)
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
        p = event_head if slug in ("events", "negotiation") else fit.MODELS / "tags.npz"
        if slug not in ("events", "negotiation"):
            require_pin(
                p, lane.read(fit.ROOT / "registration.json")["models"]["tags.npz"]
            )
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
            descriptive_reason = None
            if grid:
                descriptive_reason = (
                    "TP155 reports sensitivity to the number of topics."
                )
            elif slug in ("events", "stories"):
                descriptive_reason = (
                    "This mixed-length roster has no registered primary k."
                )
            elif slug == "negotiation":
                descriptive_reason = (
                    "Distinct people cannot be identified across bargains."
                )
            rules = {}
            for score in names:
                rules[score] = {
                    kind: (
                        op.verdict(result, kind, score=score, m=m)
                        if m is not None and descriptive_reason is None
                        else {
                            "verdict": "descriptive",
                            "reason": descriptive_reason
                            or "No planted size cleared four worlds in five.",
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
        "source": {
            "waves": WAVES,
            "support": "need-support",
            "events": "Crowd-enVENT",
            "stories": "recalled Hippocorpus",
            "negotiation": "CaSiNo dialogue roles",
            "forum": "ConvoKit Winning Arguments",
            "talk": "ConvoKit Wikipedia Talk Pages",
        }[slug],
        "texts": len(rows),
        "people": None if slug == "negotiation" else len(sizes_by_writer),
        **(
            {"dialogueRoles": len(sizes_by_writer), "dialogues": 1030}
            if slug == "negotiation"
            else {}
        ),
        "scoreNames": names,
        "ratingRule": rating_rule,
        "operatorPin": test["sha256"],
        "madePin": lane.pin(simulation),
        "tables": tables,
        **({"parentPin": lane.pin(baseline)} if rotate else {}),
        "limit": limit,
    }
