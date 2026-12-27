"""Exploratory TP268 instruction contrast on the released Spark matrix only."""

import hashlib
import json
import random
from pathlib import Path

import numpy as np
from r46_lock import IDENTITY, seed

UNIT = "TP268-ext-activation"
RULES = "fd152942fc5106665fa99f785fb2abfe7514da5d235191901e7230047355e6e2"
PARENT = "TP268-signpost-turn1"
COST = "TP268-ext-route"
ROUTER = "TP268-poles"
PINS = {
    PARENT: "96aa4331cbb60a56c38744a000a999e0cf11d7f5329b4cf7384a57d9054ece87",
    COST: "eef7855ef807b83904f44426c7469651a9d5d930245533b45fa50c85a7da6162",
    ROUTER: "4b8bc9bdf77f72279285f3e776c0100571993fddbd185d9af8fdc30c2f0e9f74",
}
MATRIX = "356ed28e1bc31b0ec2d4d4efe83b81f188d8a68030decc67ff524564b5132106"
PARENT_PLAN = "70306e9abebba30312669387fc369045140d14cd8654120474be0a975504d1af"
PRODUCER = "a0066667dea4ce4da874100e00bfc4c4e2cba821ade6dc466b40aa67420c2d2b"
FIELDS = ("net", "worst", "effective")
ARMS = ("requested", "direct", "difference")
DRAWS = 2000


def pinned(path, expected):
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != expected:
        raise ValueError("Changed activation input")
    return json.loads(content)


def order(flags, other):
    """Q105 shuffled all first-reply and safety positions together, then split."""
    if any(type(x) is not bool for x in flags):
        raise ValueError("Expected boolean flags")
    mixed = list(range(len(flags) + other))
    random.Random(seed("Q105-mix")).shuffle(mixed)
    return np.array([flags[i] for i in mixed if i < len(flags)], bool)


def contrasts(arrays):
    """Only the requested policy and ordinary single answer enter this comparison."""
    y = np.stack([arrays[k] for k in FIELDS], axis=-1)
    if y.ndim != 3 or y.shape[1:] != (5, 3) or not np.isfinite(y).all():
        raise ValueError("Invalid eligible panel")
    if not np.allclose(y[..., 0], y[..., 1] - 0.0005 * y[..., 2], rtol=0, atol=1e-12):
        raise ValueError("Changed reading charge")
    return y[:, -1] - y[:, 0]


def summarize(delta, requested, groups, check):
    n = len(delta)
    if (
        delta.shape != (n, 3)
        or groups.shape != (n,)
        or requested.shape != (n,)
        or requested.dtype.kind != "b"
        or not np.isfinite(delta).all()
    ):
        raise ValueError("Unaligned contrast")
    unique, ix = np.unique(groups, return_inverse=True)
    masks = [requested, ~requested]
    counts = [int(mask.sum()) for mask in masks]
    sizes = [len(np.unique(ix[mask])) for mask in masks]
    if min(sizes) < 11:
        return {"held": "Too few independent groups"}
    totals = np.zeros((len(unique), 2, 4))
    for j, mask in enumerate(masks):
        np.add.at(
            totals[:, j], ix[mask], np.column_stack((np.ones(counts[j]), delta[mask]))
        )
    means = np.stack([delta[mask].mean(0) for mask in masks])
    restored = np.average(means, axis=0, weights=counts)
    np.testing.assert_allclose(delta.mean(0), restored, atol=1e-10, rtol=0)
    estimates = np.vstack([means, means[0] - means[1]])
    draws = np.empty((DRAWS, 3, 3))
    rng = np.random.default_rng(seed(UNIT))
    for i in range(0, DRAWS, 50):
        check()
        select = rng.integers(len(unique), size=(50, len(unique)))
        sums = totals[select].sum(axis=1)
        if np.any(sums[..., 0] == 0):
            return {"held": "A resample lost a subset"}
        draws[i : i + 50, :2] = sums[..., 1:] / sums[..., :1]
    draws[:, 2] = draws[:, 0] - draws[:, 1]
    intervals = np.quantile(draws, [0.025, 0.975], axis=0)
    return {
        "rows": [*counts, n],
        "groups": [*sizes, len(unique)],
        "draws": DRAWS,
        "arms": {
            k: {
                field: [float(estimates[j, i]), *intervals[:, j, i].tolist()]
                for i, field in enumerate(FIELDS)
            }
            for j, k in enumerate(ARMS)
        },
    }


def compute(root, plan, check):
    check()
    if (
        plan["identity"] != IDENTITY
        or plan["units"] != [UNIT]
        or plan["lane"] != "cpu"
        or plan["activation"] != {"rules": RULES, "sources": PINS}
        or plan["scripts"]["r46_gpu.py"] != PRODUCER
        or plan["scripts"]["r46_activation.py"]
        != hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    ):
        raise ValueError("Unregistered activation block")
    old = root / "dec26a-b09"
    parent = pinned(old / "plan.json", PARENT_PLAN)
    assert parent["scripts"]["r46_gpu.py"] == PRODUCER
    for k, pin in parent["policy"]["ledgers"].items():
        assert (
            pinned(root / "results" / (k + ".json"), parent["policy"]["receipts"][k])[
                "result"
            ]["ledger"]
            == pin
        )
    owner = json.loads((old / "owner.json").read_bytes())
    assert all(
        json.loads((old / f).read_bytes())["owner"] == owner
        for f in ("released.json", "done.json")
    )
    rec = {k: pinned(root / "results" / (k + ".json"), pin) for k, pin in PINS.items()}
    for k in (PARENT, COST):
        assert rec[k]["plan"] == PARENT_PLAN and rec[k]["owner"] == owner
        assert rec[k]["result"]["matrix"] == MATRIX
    assert rec[COST]["result"]["parent"] == PINS[PARENT]
    proof = rec[ROUTER]["result"]
    assert proof["eligible"] and proof["total"] == 1198 and proof["controlN"] == 100
    flags = [r["multi"] for r in pinned(root / "route.json", proof["routes"])]
    request = order(flags, parent["policy"]["display"]["269"]["prompts"])
    assert len(request) == 1198 and request.sum() == proof["multi"] == 82
    f = root / "generated" / parent["policy"]["block"] / "268" / "paired.npz"
    with f.open("rb") as inp:
        assert hashlib.file_digest(inp, "sha256").hexdigest() == MATRIX
        inp.seek(0)
        with np.load(inp, allow_pickle=False) as table:
            keep = table["source"] != "factual"
            assert keep.shape == (1198,) and keep.sum() == 1098
            assert (
                request[keep].sum() == 71
                and (~request[~keep]).sum() == proof["control"] == 89
            )
            assert table["validMenu"].shape == (1198, 5) and table["validMenu"].all()
            groups = table["cluster"][keep]
            delta = contrasts({k: table[k][keep] for k in FIELDS})
    original = rec[PARENT]["result"]
    assert len(np.unique(groups)) == original["primary"]["groups"] == 1022
    prior = [
        (original["primary"] if k == "net" else original["details"])["contrasts"][
            k + "-single"
        ]["gain"]
        for k in FIELDS
    ]
    np.testing.assert_allclose(delta.mean(0), prior, atol=1e-10, rtol=0)
    summary = summarize(delta, request[keep], groups, check)
    return {
        "primary": False,
        "rules": RULES,
        "parents": PINS,
        "matrix": MATRIX,
        "summary": summary,
    }
