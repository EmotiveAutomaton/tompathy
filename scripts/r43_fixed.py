"""Which priority-reporting incentives require the other person's answer?"""

import itertools
from pathlib import Path

import numpy as np
import r43_sensitivity as sens
import r43_trade as trade
import word_table_lane as lane

RULE = "b9c619eb78a3e00687da85598f02dce0202a5e9aec0702aab01d1ed4d4d6276c"
SOURCE = "5284cc9766dae48911ae60ee4ab7ff7ccf26edf4285de7fd99bc58e8060e32ed"


def brute(top0, top1):
    # Twice expected points on each item. The unreported two have equal weight.
    def value(x):
        left = sum(q * (10 if i == top0 else 7) for i, q in enumerate(x))
        right = sum((3 - q) * (10 if i == top1 else 7) for i, q in enumerate(x))
        return left * right

    return np.array(max(itertools.product(range(4), repeat=3), key=value))


def exact():
    claims = np.array(list(itertools.product(range(3), repeat=2)))
    choices = {tuple(pair): brute(*pair) for pair in claims}
    tops = np.array(trade.ORDERS)[:, 0]
    compare = trade.propose((claims[:, :, None] == tops) * 0.5)
    assert np.array_equal(compare, np.array(list(choices.values())))
    differences = []
    for order in itertools.permutations(range(3)):
        weight = [5 - order.index(k) for k in range(3)]
        for opposing in range(3):
            pts = np.array(
                [
                    [choices[x, opposing] @ weight, (3 - choices[opposing, x]) @ weight]
                    for x in order
                ]
            )
            differences.extend(pts[1:] - pts[0])
    deltas = np.array(differences)
    assert deltas.shape == (36, 2)
    return {
        key: [
            int((v > 0).sum()),
            int((v == 0).sum()),
            int((v < 0).sum()),
            float(v.max()),
        ]
        for key, v in [
            ("seat1", deltas[:, 0]),
            ("seat2", deltas[:, 1]),
            ("average", deltas.mean(1)),
        ]
    }


def fixed(p, y, check):
    orders = np.asarray(trade.ORDERS)[y]
    out = np.zeros((3, 2, len(y)))
    for rank in range(3):
        for role in range(2):
            check()
            stated = orders[:, :, 0].copy()
            stated[:, role] = orders[:, role, rank]
            for reverse in (False, True):
                pts = sens.allocation(p, y, stated, reverse)
                out[rank] += pts[:, :, role] / 4
    return out[0], out[1:] - out[0]


def fixture():
    sens.negotiation_check()
    y = np.array(list(itertools.product(range(6), repeat=2)))
    truth, delta = fixed(np.ones((36, 2, 6)) / 6, y, lambda: None)
    assert np.array_equal(delta[:, 0], delta[:, 1])
    # A role with value 5 holding all three of its most important item gets 15.
    assert [3, 0, 0] @ trade.WEIGHTS[0] == 15
    assert np.array_equal(truth[0], truth[1])
    assert np.all((truth >= 0) & (truth <= 36))


def run_fixed(root, check):
    assert lane.pin(Path("docs/exchange/r43/dec21a/DECLARATIONS_2026-12-22.md")) == RULE
    path = root / "results/TP241-incentives.json"
    assert lane.pin(path) == SOURCE
    fixture()
    cases = exact()
    saved = root / "TP241-forecasts.npz"
    prev = root / "results/TP241-ask.json"
    assert lane.pin(prev) == sens.PARENTS["TP241-ask"]
    parent = lane.read(prev)["result"]
    assert lane.pin(saved) == parent["forecasts"]
    with np.load(saved, allow_pickle=False) as z:
        mask = (z["actual"] >= 0).all(1)
        assert mask.sum() == 389 and len(mask) == 396
        p, y = z["p"][-1, mask], z["y"][mask]
    truth, diff = fixed(p, y, check)
    previous = lane.read(path)["result"]["textAdded"]["balanced"][0][0]
    assert abs((truth[1] - truth[0]).mean() * 2 - previous) < 1e-10
    by = trade.draws(len(y), "TP241-fixed")
    return {
        "rule": RULE,
        "parent": SOURCE,
        "n": len(y),
        "exact": cases,
        "policy": {
            k: [trade.stats(v, by) for v in row]
            for k, row in zip(["second", "last"], diff, strict=True)
        },
    }


if __name__ == "__main__":
    fixture()
    print("Uniform weighting, role reversal and fixed-policy fixture passed.")
