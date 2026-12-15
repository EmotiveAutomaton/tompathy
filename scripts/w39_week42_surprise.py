"""Compare the original named-moment reading with two measured sentence features."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_cards import surprise_rows
from w39_week42_contrasts import adjust
from w39_week42_lead import answer_panel
from w39_week42_parent_pairs import signed

PARENT = "1ce537192d6c993803004734021723663a8a1477f7ed5a736624e44fbc9315e0"


def measure(week, check):
    import op_cell_contrast as op

    parent_path = week / "cards/TP104b/result.json"
    require_pin(parent_path, PARENT)
    parent = lane.read(parent_path)
    test = lane.read(week / "week41/selftests/cell_contrast.json")
    if not test["passed"]:
        raise ValueError("The original contrast operator failed its selftest")
    require_pin(Path(op.__file__), test["sha256"])
    prepared = surprise_rows(week, check)
    if isinstance(prepared, dict):
        raise ValueError("Named moments are unavailable")
    parts, good, mark, strata, people, totals, _, _, counts = prepared
    ratings, reader_pins = answer_panel(week, "G57", 49395)
    if list(ratings) != [row["id"] for row in parts] or counts != parent["counts"]:
        raise ValueError("Sentence order or original named-moment population changed")
    words = np.asarray([len(row["text"].split()) for row in parts])[good]
    if min(words) < 1:
        raise ValueError("Empty sentence on the matched roster")
    pleasant = signed(np.asarray(list(ratings.values()), float)[good])
    plain = np.column_stack((np.log(words), pleasant))
    reading = totals[good]
    adjusted, fold = adjust(reading, plain, mark, people, "TP104b")
    fits = {}
    for key, y in [("original", reading), ("length", plain[:, 0]),
                   ("pleasantness", pleasant), ("adjusted", adjusted)]:
        check()
        fits[key] = op.run(y, mark, ~mark, strata, people, B=2000, seed=23)
        if fits[key]["void"]:
            raise ValueError("Undefined named-moment contrast: " + key)
    old = parent["tables"]["channelSum"]["result"]["strat"]
    return {"unit": "TP163-TP104b", "pins": {"parent": PARENT, "reader": reader_pins,
            "operator": test["sha256"]}, "counts": counts, "fits": fits, "parentContrast": old,
            "replayMatches": bool(np.isclose(old, fits["original"]["strat"], atol=1e-12, rtol=0)),
            "foldWriters": [len(set(people[fold == k])) for k in range(4)],
            "plainGroupCorrelations": [float(np.corrcoef(x, mark)[0, 1]) for x in plain.T],
            "limit": "Descriptive contrast in recalled stories with a matched named moment. The reader supplies pleasantness. The earliest sentence wins a tied text match."}


def rotations(week, name, check):
    import op_cell_contrast as op
    from rapid_nulls import heads
    from scipy.special import expit
    from w39_story import panel
    from w39_week42_loss_bands import band_row

    require_pin(week / "cards/TP104b/result.json", PARENT)
    parent = lane.read(week / "cards/TP104b/result.json")
    test = lane.read(week / "week41/selftests/cell_contrast.json")
    if not test["passed"]:
        raise ValueError("The parent's contrast operator failed its selftest")
    require_pin(Path(op.__file__), test["sha256"])
    parts, good, mark, strata, people, _, scores, _, counts = surprise_rows(week, check)
    if counts != parent["counts"]:
        raise ValueError("Named-moment cohort differs")
    _, _, _, _, _, _, x, weights, bias, _, frozen = panel(week, check, include_sentence_scores=True)
    if not np.array_equal(frozen, scores) or not np.allclose(expit(x @ weights.T + bias), scores, atol=1e-5, rtol=0):
        raise ValueError("The original sentence heads do not reproduce their saved readings")
    point = parent["tables"]["channelSum"]["result"]["strat"]
    pins = {"parent": PARENT, "operator": test["sha256"]}
    plain = None
    if name.endswith("-adj"):
        p = week / "cards/TP163-TP104b/result.json"
        prior = lane.read(p)
        ratings, reader_pins = answer_panel(week, "G57", 49395)
        if prior["pins"]["reader"] != reader_pins or prior["pins"]["parent"] != PARENT or list(ratings) != [r["id"] for r in parts]:
            raise ValueError("Adjusted contrast inputs differ")
        point = prior["fits"]["adjusted"]["strat"]
        pins["adjustedParent"] = lane.pin(p)
        plain = np.column_stack((np.log([len(row["text"].split()) for row in parts]),
                                 signed(np.asarray(list(ratings.values()), float))))[good]
    folder = week / "cards" / name
    draws = []
    for i in range(200):
        check()
        path = folder / f"draw-{i:03d}.json"
        if path.exists():
            cell = lane.read(path)
            if cell["pins"] != pins or cell["draw"] != i:
                raise ValueError("Saved story rotation has different inputs")
        else:
            y = expit(x @ heads(weights, "TP164-TP104b", "rot", i).T + bias)
            total = ((y - y.mean(0)) / y.std(0)).sum(1)[good]
            if plain is not None:
                total, _ = adjust(total, plain, mark, people, "TP104b")
            contrast = op.run(total, mark, ~mark, strata, people, B=1, seed=23)
            if contrast["void"] or contrast["strat"] is None:
                raise ValueError("Undefined rotated sentence contrast")
            cell = {"pins": pins, "draw": i, "value": contrast["strat"]}
            lane.write(path, cell)
        draws.append(cell["value"])
        lane.write(folder / "progress.json", {"draws": i + 1, "total": 200, "at": lane.now()})
    return {"unit": name, "pins": pins, "counts": counts, "rotations": len(draws),
            "band": band_row(point, *np.quantile(draws, [0.025, 0.975])), "limit": "The rotation tests the orientation of the frozen channel heads on these vectors. It cannot establish a reader's experience of surprise."}
