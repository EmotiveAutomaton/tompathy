"""TP241-veto. A hypothetical refusal by either party preserves the pair's deal."""

from pathlib import Path

import numpy as np
import r43_extensions as first
import r43_trade as trade
import word_table_lane as lane

RULE = "15b51487cf81d8024b54edc09d681dcf53cd5fc5315d4088a320e46c16e3f477"
SOURCES = {
    "TP241-ask": "d2338b8994f3474bd8e90c8b7739043df8c112a899d05aaae1596ba1ab8f328c",
    "TP241-frontier": "0e4195480656e5faaf7e0e51df623e20e3a560c24589acd32c51ac5c47f403df",
}


def outcomes(proposed, actual):
    delta = proposed - actual
    loss = (delta < 0).any(-1)
    gain = np.where(loss, 0, delta.sum(-1))
    return loss, gain > 0, gain


def fixture():
    actual = np.array([[14, 20], [17, 17], [17, 17], [17, 17]])
    proposed = np.array([[19, 16], [17, 17], [17, 19], [18, 19]])
    loss, improve, kept = outcomes(proposed, actual)
    assert proposed[0].min() > actual[0].min()
    np.testing.assert_array_equal(loss, [True, False, False, False])
    np.testing.assert_array_equal(improve, [False, False, True, True])
    np.testing.assert_array_equal(kept, [0, 0, 2, 3])
    # A lottery between (+1, -1) and (-1, +3) hurts someone in both realizations.
    both = np.array([[[18, 16]], [[16, 20]]])
    assert outcomes(both, actual[1])[0].all()
    assert not outcomes(both.mean(0), actual[1])[0].any()


def share(x, by):
    if min(x.sum(1).min(), (~x).sum(1).min()) < 11:
        return None
    return trade.stats(x.mean(0), by)


def run_veto(root, check):
    assert lane.pin(Path("docs/exchange/r43/dec21a/VETO_2026-12-22.md")) == RULE
    fixture()
    for name, pin in SOURCES.items():
        assert lane.pin(root / "results" / (name + ".json")) == pin
    ask, front = [
        lane.read(root / "results" / (name + ".json"))["result"] for name in SOURCES
    ]
    path = root / "TP241-forecasts.npz"
    assert lane.pin(path) == ask["forecasts"] == front["forecasts"]
    with np.load(path, allow_pickle=False) as z:
        mask = (z["actual"] >= 0).all(1)
        assert mask.sum() == 389 and len(mask) == 396
        p, y, actual = z["p"][-1, mask], z["y"][mask], z["actual"][mask]
    by = trade.draws(len(y), "TP241-veto")
    maximum = first.frontiers(y, actual)[1] - actual.sum(1)
    np.testing.assert_allclose(maximum.mean(), front["preservingGain"][0])
    gold = ask["conditions"]["1.0"]
    targets = [ask["text"], gold["answers"], gold["combined"], front["known"]]
    beliefs = [p, *first.answers(p, first.TOP[y]), np.eye(6)[y]]
    rows, saved = {}, {}
    for name, belief, target in zip(
        ["text", "answers", "combined", "known"], beliefs, targets, strict=True
    ):
        check()
        # Map the allocation back to the original two identities before comparison.
        pts = np.stack(
            [
                first.pay(trade.propose(belief[:, ::step]), y[:, ::step])[:, ::step]
                for step in (1, -1)
            ]
        )
        np.testing.assert_allclose(
            first.objective(pts[0]).mean(0), np.array(target)[:, 0], atol=1e-10, rtol=0
        )
        loss, improve, retained = outcomes(pts, actual)
        assert (retained <= maximum).all()
        saved[name] = retained.mean(0)
        rows[name] = {
            "anyLoss": share(loss, by),
            "gainWithoutLoss": share(improve, by),
            "retained": trade.stats(saved[name], by),
        }
    return {
        "rule": RULE,
        "parents": SOURCES,
        "n": len(y),
        "rows": rows,
        "addedText": trade.stats(saved["combined"] - saved["answers"], by),
        "bound": trade.stats(maximum, by),
    }


if __name__ == "__main__":
    fixture()
    print("Individual veto and seat-order tests passed.")
