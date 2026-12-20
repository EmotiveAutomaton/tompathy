"""TP228-finish-gap. Paired length contrasts on two existing Spark forecast sets."""

from functools import partial

import numpy as np
import word_table_lane as lane
from w39_dec19c import artifact, digest
from w39_dec19c_policy import loadpart, loss, splits

PARENT = "TP228-completion"
JOB = "TP228-finish-gap"
SEED = 19228197


def compare(gain, groups, long, missing, difference, check, draws=2000):
    """Sample a prompt once across all cells, including prompts in both length groups."""
    keys, ix = np.unique(groups, return_inverse=True)
    known = ~missing
    if not (np.isfinite(gain).all() and np.isin(difference[known], [-1, 0, 1]).all()):
        raise ValueError("Invalid losses or observed mark differences")
    masks = {
        "all": np.ones(len(gain), dtype=bool),
        "both observed": known,
        "match": known & (difference == 0),
        "opposite": known & (difference != 0),
    }
    cells = {}
    for label, mask in masks.items():
        counts, sums = [], []
        for side in (~long, long):
            use = mask & side
            counts.append(np.bincount(ix[use], minlength=len(keys)))
            sums.append(np.bincount(ix[use], weights=gain[use], minlength=len(keys)))
        if min(np.count_nonzero(n) for n in counts) >= 11:
            cells[label] = (np.array(counts), np.array(sums))

    rng = np.random.default_rng(SEED)
    replicates = {label: [] for label in cells}
    for first in range(0, draws, 25):
        check()
        picks = rng.integers(len(keys), size=(min(25, draws - first), len(keys)))
        for label, (counts, sums) in cells.items():
            sizes = counts[:, picks].sum(axis=2)
            totals = sums[:, picks].sum(axis=2)
            rates = np.divide(
                totals, sizes, out=np.full_like(totals, np.nan), where=sizes > 0
            )
            replicates[label].extend(rates[0] - rates[1])

    estimates = {k: sums.sum(axis=1) / n.sum(axis=1) for k, (n, sums) in cells.items()}
    if {"match", "opposite"} <= cells.keys():
        estimates["equal mix"] = (estimates["match"] + estimates["opposite"]) / 2
        replicates["equal mix"] = np.mean(
            [replicates["match"], replicates["opposite"]], axis=0
        )
    rows = []
    for label, (short, large) in estimates.items():
        n = cells["both observed" if label == "equal mix" else label][0]
        boot = replicates[label]
        interval = (
            np.quantile(boot, [0.025, 0.975]).tolist()
            if np.isfinite(boot).all()
            else [None, None]
        )
        rows.append(
            [
                label,
                *n.sum(axis=1).tolist(),
                *np.count_nonzero(n, axis=1).tolist(),
                float(short),
                float(large),
                float(short - large),
                *interval,
            ]
        )
    return rows


def fixture():
    # Each prompt occurs at both lengths. A composition-only difference must vanish.
    groups = np.repeat(np.arange(24), 8)
    long = np.tile([False] * 4 + [True] * 4, 24)
    delta = np.tile([1, -1, 1, 0, 0, 0, 0, -1], 24)
    missing = np.zeros(len(delta), dtype=bool)
    gain = np.abs(delta) + groups / 16

    def test(values):
        return {
            r[0]: r
            for r in compare(values, groups, long, missing, delta, lambda: None, 50)
        }

    rows = test(gain)
    assert np.allclose(rows["all"][-3:], 0.5) and np.allclose(rows["equal mix"][-3:], 0)
    assert np.allclose(test(gain + long)["equal mix"][-3:], -1)
    missing[(groups >= 10) & long & (delta != 0)] = True
    rows = test(gain)
    assert "opposite" not in rows and "equal mix" not in rows
    assert rows["both observed"][2] == 82 and rows["all"][2] == 96
    return True


def run(w, name, dest, check):
    assert name == JOB and fixture()
    cards = w / "cards"
    path = cards / PARENT / "result.json"
    parent = lane.read(path)
    weights = cards / "TP228-votes/weights.npz"
    assert parent["parent"] == lane.pin(weights)
    source = cards / "TP228-arena"
    assert (
        lane.pin(source / "parts.json") == lane.read(source / "result.json")["manifest"]
    )
    meta, differences = [], []
    for i, item in enumerate(lane.read(source / "parts.json")):
        check()
        part = source / f"part-{i * 500}.npz"
        assert lane.pin(part) == item[0]
        x, m = loadpart(part)
        meta.append(m)
        differences.append(x[:, 8].toarray().ravel())
    m, delta = np.vstack(meta), np.concatenate(differences)
    assert len(m) == len(delta) == 40000
    table, pins = [], {}
    with np.load(weights, allow_pickle=False) as scores:
        for kind, _, _, test in splits(m):
            y, _, _, groups, long, missing = m[test].T
            rival = path.parent / f"{kind}-rival.json"
            assert lane.pin(rival) == parent["diagnostics"][kind]["rivalPin"]
            reduced = loss(y, np.asarray(lane.read(rival)["value"]["logits"]))
            full = loss(y, scores[kind + "scores"][test, 2])
            for flag, label in enumerate(("at most 2048", "over 2048")):
                (ref,) = [r for r in parent["rows"] if r[:2] == [kind, label]]
                use = long == flag
                assert ref[2:4] == [int(use.sum()), len(np.unique(groups[use]))]
                assert np.allclose(
                    [reduced[use].mean(), full[use].mean()],
                    ref[4:6],
                    rtol=0,
                    atol=1e-10,
                )
            output = dest / (kind + ".json")
            key = digest([name, lane.pin(__file__), lane.pin(path), kind])

            measure = partial(
                compare,
                reduced - full,
                groups,
                long.astype(bool),
                missing.astype(bool),
                delta[test],
                check,
            )

            rows = artifact(output, key, measure)
            assert rows[0][0] == "all"
            table.extend([[kind, *row] for row in rows])
            pins[kind] = lane.pin(output)
    return {
        "parent": lane.pin(path),
        "panels": pins,
        "rows": table,
        "columns": [
            "split",
            "marks",
            "short n",
            "long n",
            "short groups",
            "long groups",
            "short gain",
            "long gain",
            "difference",
            "lo",
            "hi",
        ],
    }
