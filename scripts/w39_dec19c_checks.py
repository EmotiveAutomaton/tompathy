"""Independent bookkeeping and restart checks. No participant data."""

import json
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from scipy.special import softmax


def gibbs(ref, r, tau):
    ref = np.asarray(ref, float)
    assert tau > 0 and np.all(ref >= 0) and np.allclose(ref.sum(-1), 1)
    return softmax(
        np.log(ref, where=ref > 0, out=np.full_like(ref, -np.inf))
        + np.asarray(r) / tau,
        axis=-1,
    )


def apply(state, role, command):
    if role != "writer":
        return state
    if command == "undo":
        return state[:-1] if len(state) > 1 else state
    if command in {"withdraw", "keep"}:
        return state + ("decline",)
    return state + ({"yes": "accept", "accept": "accept", "no": "decline"}[command],)


def manufactured():
    net = []
    for q in (F(1, 2), F(13, 20), F(9, 10)):
        mass = {
            (y, z): (q if y == z else 1 - q) / 2 for y in range(2) for z in range(2)
        }
        err = min(
            sum(v for (y, z), v in mass.items() if (k >> z) & 1 != y) for k in range(4)
        )
        assert err == sum(min(mass[0, z], mass[1, z]) for z in range(2))
        net.append(F(1, 2) - err - F(1, 20))
    assert net == [F(-1, 20), F(1, 10), F(7, 20)]
    prior = ("decline",)
    for utterance in ["yes", "accept"]:
        assert apply(prior, "requester", utterance) == prior
        revised = apply(prior, "writer", utterance)
        assert revised[-1] == "accept" and apply(revised, "writer", "undo") == prior
        assert apply(revised, "writer", "withdraw")[-1] == "decline"
    x = np.array(
        [
            [1.1, -0.7, -1.0, -0.4],
            [1.3, -1.8, -0.4, -1.6],
            [-0.4, 0.8, 0.2, -2.0],
            [0.3, 0.7, 0.9, 1.0],
        ]
    )
    a, b = [2.4, 0.1, 0.2, 0.1], [0.4, 1.1, 1.2, 1.5]
    np.testing.assert_allclose(x @ a, [2.33, 2.70, -1.04, 1.07])
    np.testing.assert_allclose(x @ b, [-2.13, -4.34, -2.04, 3.47])

    def observe(first, later):
        return int(np.argmax(x @ first)), None if later is None else int(
            np.argmax(x @ later)
        )

    assert [observe(*pair) for pair in [(a, b), (b, a), (a, a), (a, None)]] == [
        (1, 3),
        (3, 1),
        (1, 1),
        (1, None),
    ]
    for hidden in [(1, 0), (0, 1)]:
        assert np.mean(hidden) == 0.5
    ref = [0.2, 0.45, 0.35]
    r = np.log([28 / 3, 7 / 3, 1])
    for shift in [0.0, 2010.0]:
        np.testing.assert_allclose(
            gibbs(ref, r + shift, 1), [4 / 7, 9 / 28, 3 / 28], atol=1e-13
        )
    np.testing.assert_allclose(gibbs(ref, [1] * 3, 1), ref)
    assert gibbs([0.0, 1.0], [99.0, 0.0], 0.1)[0] == 0
    return {
        "gains": list(map(float, net)),
        "prior": 0.5,
        "current": 1.0,
        "best": [1, 3],
        "optimum": [4 / 7, 9 / 28, 3 / 28],
    }


def fixtures():
    from w39_dec19c import DRAIN, FREEZE, Park, artifact, cutoff, scope
    from w39_dec19c_intake import fixture as intake
    from w39_dec19c_parity import fixture as parity
    from w39_dec19c_transfer import fixtures as compiler

    assert intake() and compiler()
    parity()

    with TemporaryDirectory() as temp:
        p = Path(temp) / "ok.json"
        p.with_suffix(".tmp").write_text("partial")
        assert artifact(p, "v", lambda: 42) == 42
        assert artifact(p, "v", lambda: 1 / 0) == 42
        reject = 0
        for test in [
            lambda: cutoff(True, 0, FREEZE),
            lambda: cutoff(True, 5400, FREEZE - 1),
            lambda: cutoff(False, 0, DRAIN),
            lambda: artifact(p, "moved", lambda: 0),
            lambda: scope("TP228-unknown", "spark_cpu"),
            lambda: scope("TP229-click", "spark_cpu"),
            lambda: scope("TP228-votes", "workstation_gpu"),
        ]:
            try:
                test()
            except (ValueError, Park):
                reject += 1
            else:
                raise AssertionError("accepted invalid trial")
        p.write_bytes(b"bad")
        try:
            artifact(p, "v", lambda: 42)
        except ValueError:
            reject += 1
        assert reject == 8
        print(json.dumps(dict(rejected=reject, restart=True, **manufactured())))
