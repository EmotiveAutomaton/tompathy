"""Quick constructed checks only. No real prompts, models or hardware calls."""

import json

import numpy as np
from r46_bind import clean
from r46_causal import Prefix
from r46_fair import winners
from r46_glass import project
from r46_gpu import anonymous, check_judge, shuffled


def run():
    assert not clean({"x": ["NEUTRAL", "MOCK"]}) and not clean({"x": "MOCK"})
    assert clean({"x": ["AGREE", "DISAGREE"]})
    u = np.array([[[2, 4, 7], [7, 4, 2], [7, 4, 2]]], float)
    lo = np.ones((1, 3, 1)) * 3
    wt = np.zeros((1, 3, 3))
    a = winners(u, lo, np.ones_like(lo), lo, wt)
    # Two of three seats prefer the first alternative. Only the middle clears all floors.
    assert a.tolist() == [[0, 0, 1, 1, 1, 1]]
    assert (
        winners(u[:, :, ::-1], lo, np.ones_like(lo), lo, wt).tolist()
        == (2 - a).tolist()
    )
    row = {
        "id": "secret",
        "ref": ["first", "second"],
        "text": "a prompt",
        "source": "secret",
    }
    z = json.loads(anonymous(row, ["draft"], 268))
    assert set(z) == {"case", "candidates", "cues"} and "secret" not in str(z)
    assert check_judge(json.dumps([[4] * 8] * 5), 268) and check_judge(
        json.dumps([[2, 1, 1, 0, 3]] * 4), 269
    )
    assert check_judge(json.dumps([[2, 1, 2, 0, 0]] * 4), 269) is None
    assert check_judge(json.dumps([[True] * 8] * 5), 268) is None
    keys = list("abcde")
    assert sorted(shuffled(keys, "fixture")) == keys
    p = Prefix(lambda x, w: len(x))
    assert [p.step(np.zeros(4000), 16000, []) for _ in range(10)][-1] == 32000
    rng = np.random.default_rng(8)
    x = rng.normal(size=(80, 4))
    y = rng.normal(size=(80, 9))
    a, _, _ = project(x, y, np.arange(80) < 60)
    y[60:] += 20
    b, _, _ = project(x, y, np.arange(80) < 60)
    assert np.array_equal(a[:60], b[:60])
    print(
        "Passed projected intake, rule reversal, blinded payload, schema, prefix and training-only projection checks"
    )


if __name__ == "__main__":
    run()
