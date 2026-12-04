"""TP102(c): named loss and assigned emotion words on the two registered anxiety panels."""

import json

import numpy as np
import word_table_lane as lane
from day_need import CHANGE, NEEDS
from rapid_gpu import require_pin
from rapid_nulls import heads
from w39_carry import load
from w39_selected_field import GATE


def standardized(values):
    sd = values.std(axis=0)
    if not np.isfinite(values).all() or np.any(sd <= 0):
        raise ValueError("A channel contrast has no finite scale")
    return (values - values.mean(axis=0)) / sd


def outside_tags(weights, tags):
    """Projection commutes with a shared orthogonal rotation of the channel and tag heads."""
    basis = np.linalg.svd(tags, full_matrices=False)
    directions = basis[2][
        basis[1] > basis[1][0] * max(tags.shape) * np.finfo(float).eps
    ]
    return weights - weights @ directions.T @ directions


def named(week, panel, job, role, ids):
    folder = week / "jobs" / job / panel
    rec = lane.read(folder / "done.json")
    if rec["gatePin"] != GATE:
        raise ValueError("Reader used another field gate")
    require_pin(folder / "rows.jsonl", rec["rowsPin"])
    with (folder / "rows.jsonl").open(encoding="utf8") as stream:
        answers = {
            r["id"]: r["values"][role + "-loss_named"] for r in map(json.loads, stream)
        }
    if (
        len(answers) != rec["rows"]
        or len(set(ids)) != len(ids)
        or set(answers) != set(ids)
    ):
        raise ValueError(
            "Named-loss predictions and held-out features do not share a unique roster"
        )
    values = np.array(
        [
            -1 if answers[i] is None else ("no", "yes").index(answers[i]["loss_named"])
            for i in ids
        ]
    )
    if int((values >= 0).sum()) != rec["valid"]:
        raise ValueError("Named-loss valid-count binding failed")
    return values


def agreed(left, right):
    if left.shape != right.shape:
        raise ValueError("Reader arrays have different shapes")
    return np.where((left >= 0) & (left == right), left, -1)


def length_groups(ids, rows):
    lengths = {r["id"]: len(r["text"].split()) for r in rows}
    if len(rows) != len(lengths) or len(ids) != len(set(ids)) or set(ids) != lengths.keys():
        raise ValueError("Text lengths and the original named-loss roster differ")
    size = np.array([lengths[i] for i in ids])
    median = float(np.median(size))
    return {"below": size < median, "above": size > median}, {
        "medianWords": median, "tied": int((size == median).sum()), "originalTexts": len(size)}


def measure(week, card, check):
    import op_cell_contrast as contrast

    variant, source_name = card.rsplit("-", 1)
    if variant not in ("TP102c", "TP110-TP102c-agreed", "TP113-TP102c-tags-in", "TP113-TP102c-length"):
        raise ValueError("Unregistered named-loss comparison")
    panel = {"chat": "ed", "events": "envent"}[source_name]
    require_pin(week / "cards/TP101/gate/gate.json", GATE)
    root, source = load(week)
    ids = np.load(root / (panel + "-ids.npy"), allow_pickle=False)
    with np.load(root / (panel + "-mark.npz"), allow_pickle=False) as data:
        x, tags, channel, marks, writer = (
            data[k] for k in ("x", "tags", "channels", "mark", "writer")
        )
    channels = source["panels"][panel]["channels"]
    labels = ["SADNESS", "FEAR"] if panel == "ed" else ["SADNESS"]
    weights = channel[[channels.index(k) for k in labels]]
    residual = weights if variant == "TP113-TP102c-tags-in" else outside_tags(weights, tags)
    y = standardized(x @ residual.T)
    ref = lane.read(week / "copies/key-timing.json")
    require_pin(week / "copies" / ref["file"], ref["pin"])
    with np.load(week / "copies" / ref["file"], allow_pickle=False) as timing:
        if not np.array_equal(ids, timing[panel + "Ids"]):
            raise ValueError("Workstation need marks have a different original order")
        by_role = {"B": marks, "W": timing[panel + "WNeed"]}
    if panel == "ed":
        labels_word = source["TP84"]["outcomes"]["panels"][panel]["words"]
        with np.load(root / (panel + "-loss.npz"), allow_pickle=False) as d:
            words = np.array(labels_word)[d["word"]]
        anxious = np.isin(words, ["anxious", "apprehensive"])
        afraid = np.isin(words, ["afraid", "terrified"])
        missing_target = 0
    else:
        ref = lane.read(week / "copies/event-targets.json")
        require_pin(week / "copies" / ref["file"], ref["pin"])
        with np.load(week / "copies" / ref["file"], allow_pickle=False) as data:
            lookup = dict(
                zip(
                    data["id"],
                    data["values"][:, ref["targets"].index("anxious")],
                    strict=True,
                )
            )
        if len(lookup) != len(ids) or set(lookup) != set(ids):
            raise ValueError("Event self-description roster differs")
        rating = np.array([lookup[i] for i in ids])
        anxious = rating >= 6
        missing_target = int((~np.isfinite(rating)).sum())
    if variant == "TP110-TP102c-agreed":
        by_role = {"agreed": agreed(by_role["B"], by_role["W"])}
    controls = {}
    missing_marks = {}
    for role, mark in by_role.items():
        need, direction = mark.T
        if np.any(need >= len(NEEDS)) or np.any(direction >= len(CHANGE)):
            raise ValueError("Unknown need or change code")
        valid = (need >= 0) & (direction >= 0)
        loss = direction == list(CHANGE).index("loss")
        gain = direction == list(CHANGE).index("gain")
        controls[role] = float(y[valid & loss, 0].mean() - y[valid & gain, 0].mean())
        if not controls[role] > 0:
            raise ValueError("Binding fault: loss must read sadder than gain")
        missing_marks[role] = int((~valid).sum())
    selected = {
        role: named(week, panel, job, role, ids)
        for role, job in (("B", "Q42"), ("W", "G19"))
    }
    if variant == "TP110-TP102c-agreed":
        selected = {"agreed": agreed(selected["B"], selected["W"])}
    out = {
        "card": card,
        "counts": {
            "texts": len(ids),
            "writers": len(np.unique(writer)),
            "anxious": int(anxious.sum()),
            "missingTarget": missing_target,
            "missingNeedOrDirection": missing_marks,
            "missingNamedLoss": {k: int((v < 0).sum()) for k, v in selected.items()},
        },
        "control": {"lossMinusGainSadnessSD": controls},
        "tables": {},
        "scope": "Each reader supplies its own need, direction and named-loss marks. Assigned-word comparisons also use each reader's matching strata separately.",
        "limit": "The channel and named-loss readers use the same words. The Crowd-enVENT anxious field is a personality self-description.",
    }
    if variant == "TP110-TP102c-agreed":
        out["scope"] = ("Only fields used by each comparison require agreement. Named loss uses need "
                        "and named loss. Assigned words use need and direction.")
    elif variant == "TP113-TP102c-tags-in":
        out["scope"] = "The original channel weights retain their tag directions. All other choices are fixed."
    sections = None
    if variant == "TP113-TP102c-length":
        from w39_selected_field import roster

        sections, info = length_groups(ids, roster(week, panel))
        out["scope"] = ("Compare texts strictly below and above the whole source panel’s median "
                        "whitespace word count. Exclude ties and preserve the full-panel channel scaling.")
        out["counts"]["lengthSplit"] = info
        for name, mask in sections.items():
            info[name] = {"texts": int(mask.sum()), "writers": len(np.unique(writer[mask])),
                          "anxious": int((anxious & mask).sum())}
            for role, pair in by_role.items():
                good = mask & (pair >= 0).all(axis=1)
                loss = good & (pair[:, 1] == list(CHANGE).index("loss"))
                gain = good & (pair[:, 1] == list(CHANGE).index("gain"))
                diff = float(y[loss, 0].mean() - y[gain, 0].mean())
                if not diff > 0:
                    raise ValueError("The subset failed the named-loss positive control")
                controls[name + "/" + role] = diff
    rotations = np.empty((200, len(x), len(labels)), dtype=np.float64)
    for index in range(200):
        check()
        rotations[index] = standardized(x @ heads(residual, "TP102", "rot", index).T)

    def compare(key, index, cell_a, cell_b, strata, kind):
        for name, mask in (sections or {"": slice(None)}).items():
            check()
            v = contrast.run(y[mask, index], cell_a[mask], cell_b[mask], strata[mask], writer[mask],
                             y_rot=rotations[:, mask, index], B=2000, seed=23)
            out["tables"][name + "/" + key if name else key] = {
                "result": v, "verdict": contrast.verdict(v, kind, m=0.10 if kind == "no_higher" else None)}

    for role, mark in selected.items():
        need, direction = by_role[role].T
        valid = (need >= 0) & (direction >= 0)
        use = anxious & (need >= 0)
        compare(
            role + "/named-loss/SADNESS",
            0,
            use & (mark == 1),
            use & (mark == 0),
            need,
            "higher",
        )
        if panel == "ed":
            for index, label in enumerate(labels):
                compare(
                    role + "/assigned-word/" + label,
                    index,
                    anxious & valid,
                    afraid & valid,
                    need * len(CHANGE) + direction,
                    "higher" if label == "SADNESS" else "no_higher",
                )
    if variant != "TP102c":
        prior = lane.read(week / "cards" / ("TP102c-" + source_name) / "result.json")
        for key, row in out["tables"].items():
            primary_key = key.split("/", 1)[1] if sections else key
            role, contrast_name = primary_key.split("/", 1)
            refs = ("B", "W") if role == "agreed" else (role,)
            row["primaryVerdicts"] = {r: prior["tables"][r + "/" + contrast_name]["verdict"]["word"]
                                      for r in refs}
            row["changedFrom"] = [r for r, word in row["primaryVerdicts"].items()
                                  if word != row["verdict"]["word"]]
    return out
