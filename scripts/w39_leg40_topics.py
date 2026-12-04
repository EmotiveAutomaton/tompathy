"""Topic cards on released writer ratings with the original writer roster and frozen scores."""

from pathlib import Path

import numpy as np
import week_spark as fit
import word_table_lane as lane
from day_need import NEEDS
from rapid_gpu import require_pin
from rapid_nulls import heads
from w39_atlas import wave_concern_items
from w39_cards import CHANNELS
from w39_episodes import GROUPS, group_scores, number
from w39_frozen import REG
from w39_leg40 import write
from w39_source import COSO, SCALES, SUPPORT, WAVES
from w39_waves import frozen, per_text
from w39_worry_followup import MAPPING, load_answers

NAMES = {"waves": WAVES, "support": SUPPORT, "coso": COSO}
QUESTIONS = {
    "TP117": "Does a writer’s topic mix predict her own ratings?",
    "TP118": "Does a topic profile predict its corresponding need better than other needs?",
    "TP119": "Does the acceptance reading add after accounting for a writer’s topics?",
}
LIMITS = {
    "TP117": "A small number of texts gives a coarse topic mix. The topics are regions in a frozen vector space.",
    "TP118": "A topic profile comes from other writers’ reader-assigned marks. A single text supplies limited evidence about a writer.",
    "TP119": "Six texts cannot separate the writer’s contribution to a residual from the days on which she wrote.",
}


def marks(week, source, rows, role):
    answers = load_answers(
        week / "jobs" / ("Q39" if role == "B" else "G18") / source, rows, role + "-need"
    )
    return {
        "need": np.array([list(NEEDS).index(a["need"]) if a else -1 for a in answers]),
        "direction": np.array(
            [
                ("neither", "gain", "loss").index(a["change"]) if a else -1
                for a in answers
            ]
        ),
    }


def worry_control(week, check):
    import op_own_cross as own

    dest = week / "leg40/topic-inputs/worry-control.json"
    if dest.is_file():
        return lane.read(dest)
    rows, data = frozen(week, WAVES, ("ten", "x", "worry"), check)
    _, (who, _, _), y, obs, _ = per_text(rows, data)
    previous = week / "cards/TP109-waves-scales/result.json"
    old = lane.read(previous)["tables"]["worry"]["cells"][0]
    actual = own.run(obs[:, -1:], y[:, :1], [(0, 0)], who, B=2000, seed=23)["cells"][0]
    fields = ("rho", "lo", "hi")
    r = {
        "earlierPin": lane.pin(previous),
        "old": {k: old[k] for k in fields},
        "actual": {k: actual[k] for k in fields},
        "sameAtThreePlaces": all(
            round(actual[k], 3) == round(old[k], 3) for k in fields
        ),
        "texts": len(who),
        "writers": len(np.unique(who)),
    }
    write(dest, r)
    return r


def source_panel(week, source, check):
    fields = ("x", "ten", "worry", "needX", "tagLogits") if source != COSO else ("x",)
    rows, d = frozen(week, source, fields, check)
    if source == COSO:
        from w39_social import SCORES, survey

        all_people = np.unique([r["writer"] for r in rows])
        survey_ratings, _ = survey(week, rows, all_people)
        ix = np.array([r["kind"] != "cookie" for r in rows])
        rows = [r for r in rows if r["kind"] != "cookie"]
        d = {k: v[ix] for k, v in d.items()}
    people, who = np.unique([r["writer"] for r in rows], return_inverse=True)
    types = np.unique([r["kind"] for r in rows], return_inverse=True)[1]
    if source == WAVES:
        names = sorted(lane.read(MAPPING)["items"])
        selected = [
            r for r in rows if r["kind"] in ("long", "short") and r["wave"] == 3
        ]
        concern = wave_concern_items(selected, names)
        index = {r["writer"]: i for i, r in enumerate(selected)}
        emo = np.full((len(people), len(SCALES)), np.nan)
        for i, person in enumerate(people):
            vals = [
                [number(r["measures"].get(k), 9) for k in SCALES]
                for r in rows
                if r["writer"] == person and r["kind"] in ("long", "short")
            ]
            if vals:
                vals = np.asarray(vals)
                obs = np.isfinite(vals).sum(0)
                emo[i] = np.divide(
                    np.nansum(vals, axis=0),
                    obs,
                    out=np.full(len(obs), np.nan),
                    where=obs > 0,
                )
        y = np.column_stack(
            (
                [
                    concern[index[p]] if p in index else np.full(len(names), np.nan)
                    for p in people
                ],
                emo,
            )
        )[who]
        mapping = {
            k: (list(NEEDS).index(v), -1)
            for k, v in lane.read(MAPPING)["items"].items()
            if v
        }
        scores = names + list(SCALES)
    elif source == SUPPORT:

        def item(r, g, kind):
            return np.mean(
                [number(r["measures"].get(g + kind + str(i))) for i in (1, 2, 3)]
            )

        scores = ["competence", "relatedness"]
        y = np.asarray(
            [[item(r, g, "s") - item(r, g, "f") for g in "cr"] for r in rows]
        )
        mapping = {
            "competence": (list(NEEDS).index("competence"), 1),
            "relatedness": (list(NEEDS).index("belonging"), 1),
        }
    else:
        y = survey_ratings[np.searchsorted(all_people, people)][who]
        scores = list(SCORES)
        mapping = {}
    return rows, d, who, types, y, scores, mapping


def reading_panel(d, check):
    require_pin(fit.ROOT / "registration.json", REG)
    weights = fit.MODELS / "tags.npz"
    require_pin(
        weights, lane.read(fit.ROOT / "registration.json")["models"]["tags.npz"]
    )
    with np.load(weights, allow_pickle=False) as f:
        tw, tb = f["weights"], f["bias"]
    if not np.allclose(d["needX"] @ tw.T + tb, d["tagLogits"], atol=1e-5):
        raise ValueError("Original tag logits differ")
    col = list(GROUPS).index("Belonging")
    obs = np.column_stack(
        (group_scores(d["tagLogits"])[:, col], d["worry"].reshape(-1), d["ten"])
    )
    rotated = np.empty((200, len(obs)))
    for i in range(200):
        check()
        rw = heads(tw, "TP119", "rot", i)
        rotated[i] = group_scores(d["needX"] @ rw.T + tb)[:, col]
    return obs, rotated


def measure(week, name, check):
    import op_topics as op

    card, slug = name.split("-")
    source = NAMES[slug]
    dest = week / "cards" / name
    counts = {}
    control = worry_control(week, check)
    rows, d, who, types, y, scores, mapping = source_panel(week, source, check)
    counts.update(
        texts=len(rows),
        writers=len(np.unique(who)),
        types=len(np.unique(types)),
        scoreNames=scores,
    )
    rnames = ["acceptance", "worry", *CHANNELS]
    readargs = {}
    if card == "TP119":
        obs, rot = reading_panel(d, check)
        sign = np.ones((len(rnames), len(scores)))
        if source == WAVES:
            sign[0, scores.index("separatedfamily")] = -1
        readargs = {
            "readings": obs,
            "readings_rot": rot,
            "rot_reading": 0,
            "reading_sign": sign,
            "reading_names": rnames,
        }
    roles = ("B", "W") if card == "TP118" else ("both",)
    tables = {}
    sizes = (16, 8, 32) if card != "TP119" or source == SUPPORT else (32, 16, 8)
    for role in roles:
        args = dict(readargs)
        if card == "TP118":
            args.update(
                marks=marks(week, source, rows, role),
                need_levels=list(range(list(NEEDS).index("none"))),
                need_of_score=mapping,
            )
        for remove in (True, False) if source == WAVES else (True,):
            for k in sizes:
                check()
                key = f"{role}-k{k}-" + ("adjusted" if remove else "unadjusted")
                file = dest / "cells" / (key + ".json")
                if not file.exists():
                    z = op.run(
                        d["x"],
                        who,
                        types,
                        y,
                        k=k,
                        n_folds=5,
                        n_perm=1000,
                        B=2000,
                        seed=23,
                        remove_type=remove,
                        score_names=scores,
                        **args,
                    )
                    if "writers" in z:
                        write(dest / "writer-rows" / (key + ".json"), z.pop("writers"))
                    verdicts = {}
                    if card == "TP117" or (card == "TP118" and source == SUPPORT):
                        verdicts["mix_predicts"] = {
                            s: op.verdict(z, "mix_predicts", score=s) for s in scores
                        }
                    if card == "TP118":
                        verdicts["topic_need_own_above_cross"] = {
                            s: op.verdict(z, "topic_need_own_above_cross", score=s)
                            for s in mapping
                        }
                    if card == "TP119":
                        s = "relatedness" if source == SUPPORT else "separatedfamily"
                        for v in ("residual_adds", "reading_is_topic"):
                            verdicts[v] = op.verdict(
                                z, v, reading="acceptance", score=s, m=0.05
                            )
                    write(file, {"result": z, "verdicts": verdicts})
                tables[key] = lane.read(file)
                write(dest / "progress.json", {"cells": len(tables), "last": key})
    write(
        dest / "result.json",
        {
            "card": name,
            "source": source,
            "control": control,
            "counts": counts,
            "tables": tables,
            "operatorPin": lane.pin(Path(op.__file__)),
            "limit": LIMITS[card],
        },
    )
    return 0


def publish(data):
    card = data["card"].split("-")[0]
    number = lambda value: "—" if value is None else f"{value:.3f}"
    rows = []
    for key, cell in data["tables"].items():
        z = cell["result"]
        v = cell["verdicts"]
        if z["void"]:
            rows.append(f"| {key} | void | {z['reason']} |")
            continue
        calls = [
            p["verdict"]
            for value in v.values()
            for p in ([value] if "verdict" in value else value.values())
        ]
        rows.append(
            f"| {key} | {calls.count('met')} / {len(calls)} | {z['topics']['size_min']} |"
        )
    target = 32 if card == "TP119" and data["source"] == WAVES else 16
    details = []
    registered = {}
    for role in sorted({key.split("-")[0] for key in data["tables"]}):
        for k in (i for i in (32, 16, 8) if i <= target):
            key = f"{role}-k{k}-adjusted"
            cell = data["tables"].get(key)
            if cell and not cell["result"]["void"]:
                break
        else:
            details.append(
                f"All available registered topic counts for {role} were void."
            )
            continue
        registered[role] = key
        z, verdicts = cell["result"], cell["verdicts"]
        if "mix_predicts" in verdicts:
            calls = verdicts["mix_predicts"]
            met = sum(c["verdict"] == "met" for c in calls.values())
            scored = [
                (v["skill"], s)
                for s, v in z["stage1"].items()
                if v["skill"] is not None
            ]
            if scored:
                _, top = max(scored)
                v = z["stage1"][top]
                details.append(
                    f"At {k} topics, {role} met {met} of {len(calls)} rating comparisons. "
                    f"The largest held-out correlation was {number(v['skill'])} for {top}, "
                    f"95% interval [{number(v['lo'])}, {number(v['hi'])}], shuffled-writer band "
                    f"[{number(v['band_lo'])}, {number(v['band_hi'])}]."
                )
        if "topic_need_own_above_cross" in verdicts:
            for score, call in verdicts["topic_need_own_above_cross"].items():
                v = z["need"][score]
                details.append(
                    f"At {k} topics reader {role}'s {score} cell was {number(v['own'])} "
                    f"[{number(v['own_lo'])}, {number(v['own_hi'])}], "
                    f"shuffle band [{number(v['band_lo'])}, {number(v['band_hi'])}]. "
                    f"The registered own-versus-cross call was {call['verdict']}."
                )
        if "residual_adds" in verdicts:
            score = "relatedness" if data["source"] == SUPPORT else "separatedfamily"
            v = z["stage2"]["acceptance"][score]
            details.append(
                f"At {k} topics the raw, residual and topic-only ties to {score} were "
                f"{number(v['raw'])}, {number(v['resid'])} and {number(v['topic'])}. "
                f"The residual interval was [{number(v['resid_lo'])}, {number(v['resid_hi'])}] "
                f"and the rotated band was [{number(v['resid_rot_lo'])}, {number(v['resid_rot_hi'])}]. "
                f"Residual adds was {verdicts['residual_adds']['verdict']}. "
                f"Reading is topic was {verdicts['reading_is_topic']['verdict']}."
            )
    control = data["control"]
    c = control["actual"]
    control_text = (
        f"The worry positive control gave {number(c['rho'])} "
        f"[{number(c['lo'])}, {number(c['hi'])}] against .514 [.493, .534]."
    )
    headline = " ".join(details) or "All registered cells were void."
    if not control["sameAtThreePlaces"]:
        headline = "Unchecked. The worry positive control differed. " + headline
    return {
        **data,
        "registeredFits": registered,
        "question": QUESTIONS[card],
        "prediction": {
            "TP117": "Topic mix predicts writer ratings above shuffled writers.",
            "TP118": "The corresponding need cell exceeds its cross cells.",
            "TP119": "The residual adds in the registered acceptance cell.",
        }[card],
        "size": f"{data['counts']['writers']:,} writers, {data['counts']['texts']:,} texts.",
        "numbers": control_text
        + "\n\n"
        + "\n\n".join(details)
        + "\n\n| Fit | Verdicts met / tried | Smallest topic or reason |\n| --- | --- | --- |\n"
        + "\n".join(rows),
        "verdict": "see registered cells"
        if data["control"]["sameAtThreePlaces"]
        else "unchecked",
        "headline": headline,
    }
