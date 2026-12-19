"""Exactly integrate undisclosed transitions in two constructed mechanisms."""

import itertools
import math

import numpy as np
from w39_dec18b_stress import source_matrix


def crossing(left, right, base):
    if left <= base + 1.0e-12:
        return 0.0
    if right > base or right == left:
        return None
    return (left - base) / (left - right)


def evaluate(actual, belief, refusal):
    u, _, _, _, _ = source_matrix(0.8, 0.8, 0.78, actual, refusal)
    _, terminal, net, _, _ = source_matrix(0.8, 0.8, 0.78, belief, refusal)
    chosen = int(net.argmax())
    return float(
        u[chosen, np.arange(3), terminal[chosen]].sum() - [0, 0.02, 0.03][chosen]
    )


def flip(p, h):
    return h + (1 - 2 * h) * p


def mixture(n, refusal, hazard, assumed):
    same = (1 - 0.32 * (1 - refusal)) ** n
    cases = [(0.5 * (1 + same), 1 / (1 + same)), (0.5 * (1 - same), 0.0)]
    assert abs(sum(m * q for m, q in cases) - 0.5) < 1e-12
    return sum(
        m * evaluate(flip(q, hazard), flip(q, assumed), refusal) for m, q in cases
    )


def hazard(check):
    rows = []
    for n, f in itertools.product([1, 4, 16], [0.0, 0.25, 0.60]):
        check()
        fixed = source_matrix(0.8, 0.8, 0.78, 0.5, f)[2]
        archive = float(fixed[2])
        stable = mixture(n, f, 0.0, 0.0)
        reversed_role = mixture(n, f, 1.0, 0.0)
        gap = crossing(stable, reversed_role, archive)
        for h in [0.0, 0.05, 0.1, 0.15, 0.25, 0.5, 0.75, 1.0]:
            values = [mixture(n, f, h, a) for a in [0.0, h, 0.05, 0.25]]
            assert math.isclose(
                values[0], (1 - h) * stable + h * reversed_role, abs_tol=1.0e-12
            )
            assert values[1] + 1.0e-12 >= max(*values, float(max(fixed)))
            if h == 0.5:
                assert math.isclose(values[1], max(fixed), abs_tol=1.0e-12)
            rows.append([n, f, h, *values, float(max(fixed)), archive, 0.75, gap])
    return {
        "columns": [
            "pairs",
            "refusal",
            "actual flip",
            "stable",
            "known rate",
            "assume .05",
            "assume .25",
            "best fixed",
            "archive",
            "stop",
            "archive crossing",
        ],
        "rows": rows,
    }


def loss(actual, forecast):
    return -actual * math.log(forecast) - (1 - actual) * math.log1p(-forecast)


def portability(check):
    rows = []
    for reliability in [0.5, 0.6, 0.75, 0.9]:
        check()
        p = 0.30 + 0.4 * reliability
        blind = math.log(2.0)
        threshold = crossing(-loss(p, p), -loss(1 - p, p), -blind)
        for h in [0.0, 0.1, 0.25, 0.5, 0.75, 1.0]:
            # Average both signs. Only the latent purposes depend on the transition.
            correct = flip(reliability, h)
            actual = 0.30 + 0.4 * correct
            frozen = loss(actual, p)
            aware = loss(actual, actual)
            explicit = loss(0.7, 0.7)
            assert explicit - 1.0e-12 <= aware <= min(frozen, blind) + 1.0e-12
            world = 0.0
            for high in [False, True]:
                for old in [False, True]:
                    for new in [False, True]:
                        mass = (
                            0.5
                            * (reliability if high == old else 1 - reliability)
                            * (h if old != new else 1 - h)
                        )
                        world += mass * loss(
                            0.70 if new else 0.30, p if high else 1 - p
                        )
            assert math.isclose(world, frozen, abs_tol=1.0e-12)
            if h == 0.5 or reliability == 0.5:
                assert math.isclose(aware, blind, abs_tol=1.0e-12)
            rows.append(
                [
                    reliability,
                    h,
                    blind,
                    frozen,
                    aware,
                    explicit,
                    blind - frozen,
                    threshold,
                ]
            )
    return {
        "columns": [
            "reliability",
            "flip",
            "blind",
            "frozen",
            "known rate",
            "explicit",
            "frozen gain",
            "blind crossing",
        ],
        "rows": rows,
    }


def selftest():
    assert crossing(1.0, 0.0, 0.75) == 0.25 and crossing(0.0, 0.5, 0.75) == 0.0
    assert crossing(1.0, 0.8, 0.75) is None
    assert math.isclose(loss(0.5, 0.5), math.log(2.0))
    assert math.isclose(evaluate(0.5, 0.5, 0), 0.7806)
    assert math.isclose(evaluate(1.0, 0.0, 1.0), 0.75)
    assert flip(0.9, 0.5) == 0.5
    return "analytic crossing, log loss, disclosure and refusal checks passed"


def run(w, name, dest, check):
    selftest()
    return {"TP217-hazard": hazard, "TP219-portability": portability}[name](check)
