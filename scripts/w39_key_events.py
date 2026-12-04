"""TP100: fit the registered key on chat and apply it without refitting to events."""

import numpy as np
import word_table_lane as lane
from day_need import CHANGE, NEEDS
from rapid_gpu import require_pin
from rapid_nulls import heads
from scipy.special import expit, logit
from w39_anxiety_loss import outside_tags
from w39_carry import load


def arm_inputs(timing, marks):
    change = marks[:, 1]
    direction = np.full(len(change), -1)
    for value, word in enumerate(("neither", "gain", "loss")):
        direction[change == list(CHANGE).index(word)] = value
    return {"need": marks[:, 0], "direction": direction, "timing": timing}


def agreed_keys(keys):
    left, right = keys["B"], keys["W"]
    valid = np.logical_and.reduce([(left[k] >= 0) & (left[k] == right[k]) for k in left])
    return {k: np.where(valid, v, -1) for k, v in left.items()}


def intercept(x, weight, scores):
    result = np.median(
        logit(scores[(scores > 0) & (scores < 1)])
        - (x @ weight)[(scores > 0) & (scores < 1)]
    )
    if not np.isfinite(result) or not np.allclose(
        scores, expit(x @ weight + result), atol=1e-5, rtol=0
    ):
        raise ValueError("Original channel probabilities do not reproduce")
    return result


def measure(week, card, check):
    import op_keys_carry as op

    stories = card in ("TP100-stories", "TP113-TP100-stories-tags-in", "TP110-TP100-stories-agreed")
    sensitivity = card in ("TP113-TP100-tags-in", "TP113-TP100-stories-tags-in")
    companion = card in ("TP110-TP100-agreed", "TP110-TP100-stories-agreed")
    primary = "TP100-stories" if stories else "TP100-events"
    if not sensitivity and not companion and card not in ("TP100-events", "TP100-stories"):
        raise ValueError("Unexpected transfer unit")
    panels, counts = load_panels(week, stories, sensitivity, companion, check)
    return score_panels(week, card, primary, panels, counts, check, op)


def load_panels(week, stories, sensitivity, companion, check):
    root, source = load(week)
    meta = lane.read(week / "copies/key-timing.json")
    file = week / "copies" / meta["file"]
    require_pin(file, meta["pin"])
    panels, counts = [], {}
    with np.load(file, allow_pickle=False) as timing:
        for panel in ("ed",) if stories else ("ed", "envent"):
            ids = np.load(root / (panel + "-ids.npy"), allow_pickle=False)
            if not np.array_equal(ids, timing[panel + "Ids"]):
                raise ValueError("Timing was prepared in another order")
            with np.load(root / (panel + "-mark.npz"), allow_pickle=False) as f:
                x, weights, scores, writer, bmark, tags = (
                    f[k] for k in ("x", "channels", "scores", "writer", "mark", "tags")
                )
            labels = source["panels"][panel]["channels"]
            keys = {
                role: arm_inputs(timing[panel + "Timing"][:, j], m)
                for j, (role, m) in enumerate(
                    (("B", bmark), ("W", timing[panel + "WNeed"]))
                )
            }
            if companion:
                keys = {"agreed": agreed_keys(keys)}
            for w, s in zip(weights, scores.T, strict=True):
                intercept(x, w, s)
            residual = weights if sensitivity else outside_tags(weights, tags)
            panels.append(
                {
                    "x": x,
                    "w": residual,
                    "y": x @ residual.T,
                    "scores": scores,
                    "labels": labels,
                    "keys": keys,
                    "writer": writer,
                }
            )
            counts[panel] = dict(
                meta["counts"][panel],
                writers=len(np.unique(writer)),
                jointValid={
                    role: int(np.logical_and.reduce([v >= 0 for v in k.values()]).sum())
                    for role, k in keys.items()
                },
            )
    if stories:
        from w39_story_keys import held_panel

        story, counts["stories"] = held_panel(week, check, keep_tags=sensitivity)
        if companion:
            story["keys"] = {"agreed": agreed_keys(story["keys"])}
            counts["stories"]["agreedUsable"] = int((story["keys"]["agreed"]["need"] >= 0).sum())
        panels.append(story)
    return panels, counts


def score_panels(week, card, primary, panels, counts, check, op):
    stories = card in ("TP100-stories", "TP113-TP100-stories-tags-in", "TP110-TP100-stories-agreed")
    sensitivity = card in ("TP113-TP100-tags-in", "TP113-TP100-stories-tags-in")
    companion = card in ("TP110-TP100-agreed", "TP110-TP100-stories-agreed")
    ed, ev = panels
    labels = ["SADNESS", "PRIDE"] + [
        k for k in ev["labels"] if k not in ("SADNESS", "PRIDE")
    ]
    levels = list(range(list(NEEDS).index("none")))
    tables, controls = {}, {}
    for label in labels:
        observed = []
        null = []
        for d in panels:
            ix = d["labels"].index(label)
            observed.append(d["y"][:, ix])
            preds = np.empty((200, len(d["writer"])))
            for j in range(200):
                check()
                rot = heads(d["w"][ix : ix + 1], "TP100", "rot", j)[0]
                preds[j] = d["x"] @ rot
            null.append(preds)
        for role in ed["keys"]:
            check()
            r = op.run(
                observed[0],
                ed["keys"][role],
                observed[1],
                ev["keys"][role],
                ev["writer"],
                levels,
                y_fit_rot=null[0],
                y_new_rot=null[1],
                B=2000,
                seed=23,
            )
            v = {
                k: op.verdict(r, k, m=0.02 if k == "several_not_above_none" else None)
                for k in (
                    "several_beats_none",
                    "several_beats_one",
                    "several_not_above_none",
                )
            }
            tables[role + "/" + label] = {"result": r, "operatorVerdicts": v}
            if label in ("SADNESS", "PRIDE"):
                controls[role + "/" + label] = (
                    r["skill_NONE_lo"] is not None and r["skill_NONE_lo"] > 0
                )
    for key, row in tables.items():
        role = key.split("/")[0]
        if not all(controls[role + "/" + label] for label in ("SADNESS", "PRIDE")):
            row["disposition"] = "held by positive control"
        else:
            v = row["operatorVerdicts"]
            row["disposition"] = (
                "several needs"
                if v["several_beats_none"]["word"] == "met"
                else "no need shown"
                if v["several_not_above_none"]["word"] == "met"
                else "undecided"
            )
    if sensitivity:
        original = lane.read(week / "cards" / primary / "result.json")["tables"]
        for key, row in tables.items():
            row["primaryDisposition"] = original[key]["disposition"]
            row["turnedOver"] = row["disposition"] != original[key]["disposition"]
    if companion:
        original = lane.read(week / "cards" / primary / "result.json")["tables"]
        for key, row in tables.items():
            label = key.split("/")[1]
            row["primaryDispositions"] = {
                role: original[role + "/" + label]["disposition"] for role in ("B", "W")
            }
            row["scope"] = "Both readers agree on timing, need and direction in fit and evaluation."
            if stories:
                row["scope"] = "Both readers agree on chat timing, need and direction. Story timing comes from Q30; agreement there applies to need and direction."
                row["changedFrom"] = [r for r, v in row["primaryDispositions"].items() if row["disposition"] != v]
    if card == "TP100-stories":
        events = lane.read(week / "cards/TP100-events/result.json")
        for key, row in tables.items():
            comparison = events["tables"].get(key)
            row["eventDisposition"] = comparison["disposition"] if comparison else None
            row["differentFromEvent"] = (
                row["disposition"] != comparison["disposition"] if comparison else None
            )
            row["scope"] = "Descriptive story-sentence comparison"
    return {
        "card": card,
        "counts": counts,
        "control": controls,
        "tables": tables,
        "timingRule": lane.read(week / "copies/key-timing.json")["rule"]
        if not stories
        else "Chat uses unanimous timing. Each changed story sentence uses its original Q30 timing.",
        "missing": "SHAME has no active event head; its rule and rotated comparison are undefined.",
        "limit": "The rule is evaluated only on reports with unambiguous saved timing. Both the need and timing are reader judgments. This does not establish how a writer felt.",
    }
