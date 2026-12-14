"""Matched comparison of corrected leads using the saved TP176 event folds."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_topup_lag import operator, writer_draws
from w39_week42_topup_writer import RATINGS, panel, topic_reading

SPEC = Path(__file__).with_name("w39_week42_writer_pair_registration.json")


def difference(writer, observers):
    a, b = np.asarray(writer), np.asarray(observers)
    if a.shape != b.shape or a.ndim != 1 or len(a) < 2 or not np.isfinite([a, b]).all():
        raise ValueError("Expected the point followed by matched finite draws")
    delta = a - b
    lo, hi = np.quantile(delta[1:], [.025, .975])
    return {"writer": float(a[0]), "observers": float(b[0]), "est": float(delta[0]),
            "lo": float(lo), "hi": float(hi)}


def measure(week, check):
    from w39_week41 import use_operators

    use_operators(week, ("bundle43", "bundle42", "bundle41", "bundle40", "bundle"))
    spec = lane.read(SPEC)
    root = week / "cards"
    for name, pin in spec["parents"].items():
        require_pin(root / name / "result.json", pin)
    prior = lane.read(root / "TP176-readers/result.json")
    writers, vectors, tags, feelings, plain, own, human, pins, cal = panel(week, check)
    if any(prior["pins"][k] != value for k, value in pins.items()):
        raise ValueError("TP176 event panel changed")
    pins = dict(prior["pins"])
    require_pin(root / "TP176-writer/event-folds.npz", pins.pop("sharedFolds"))
    blocks, folds, void, _, _ = topic_reading(week, writers, vectors, feelings, pins, check)
    if void or own.shape != (1200, 22) or human.shape != own.shape:
        raise ValueError("Unexpected event panel")
    op = operator(week)
    require_pin(Path(op.__file__), pins["leadOperator"])
    factor = op._factor

    def valid(*args):
        value = factor(*args)
        if not np.isfinite(value):
            raise ValueError("Undefined TP176 correction")
        return value

    # This operator instance is private to the check. Prevent min(1.0, NaN).
    op._factor = valid
    a, _ = op._blocks({"topics": blocks, "tags": tags}, 1200, 5, "reading", False)
    b, _ = op._blocks(plain, 1200, 5, "plain", True)
    draws = writer_draws(writers, 0, 2000)
    reliability = np.array([1., cal["readerAgreement"]])
    comparisons, across = {}, []
    for i, rating in enumerate(RATINGS):
        arms = []
        for arm, outcomes in (("writer", own), ("readers", human)):
            check()
            y = outcomes[:, i:i + 1]
            pa, pb, pab = (op._oof(y, f, folds, 5, 1.) for f in (a, b, a+b))
            _, est, bt, _, _ = op._stats(y, pa, pb, pab, draws, np.hstack(b), reliability)
            cell = prior["paired"][rating][arm]["estimates"]["lead_corrected"]
            bounds = np.quantile(bt[:, 0, 2], [.025, .975])
            if not np.allclose([est[0, 2], *bounds], [cell["est"], cell["lo"], cell["hi"]],
                               rtol=0, atol=1e-10):
                raise ValueError("TP176 original points or intervals do not reproduce")
            arms.append(np.r_[est[0, 2], bt[:, 0, 2]])
        comparisons[rating] = difference(*arms)
        across.append(arms)
    return {"status": "exploratory", "writers": len(writers), "draws": len(draws),
            "mean": difference(*np.mean(across, axis=0)), "pointwise": comparisons,
            "selectedAfterCount": "predict_event", "factorsAllDefined": True,
            "reproducedIntervals": 2 * len(RATINGS),
            "pins": {"sources": prior["pins"], "parents": spec["parents"], "registration": lane.pin(SPEC)}}
