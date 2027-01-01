"""Verify prospective cutoffs and signed stranger draws without refitting a model."""

import hashlib
import json

import numpy as np
from r49_lock import seed
from r49_partner import CLOCK, MARGIN, split, strangers, verify_clock
from r49_stage import pin


def check_match(matched, receipt):
    g, folds, seconds = (matched[k] for k in ("groups", "folds", "seconds"))
    keys, ends = matched["keys"], matched["endSample"]
    n = receipt["counts"]["used"]
    if (
        receipt["clock"] != CLOCK
        or receipt["marginSamples"] != MARGIN
        or json.loads(matched["counts"].item()) != receipt["counts"]
        or keys.shape != (n, 4)
        or keys.dtype.kind not in "iu"
        or np.any(keys < 0)
        or len(np.unique(keys[:, :2], axis=0)) != n
        or any(v.shape != (n,) for v in (g, seconds, folds, ends))
        or not np.isfinite(seconds).all()
        or np.any(seconds < 0.25)
        or set(g) != set(range(27))
        or not np.array_equal(folds, split(g))
        or verify_clock(keys, ends) != receipt["shortened"]
    ):
        raise ValueError("changed partner roster or forecast clock")
    return g, folds, seconds


def check_swap(row, index, matched_pin, groups, folds, seconds):
    """Replay the original component rotation and interval from the saved loss vector."""
    gains = row["gain"]
    donor = row["donor"]
    if (
        row["index"].item() != index
        or row["link"].item() != matched_pin
        or donor.dtype.kind not in "iu"
        or donor.shape != groups.shape
        or gains.shape != (27,)
        or not np.isfinite(gains).all()
        or not np.array_equal(
            donor,
            strangers(
                groups,
                folds,
                seconds,
                np.random.default_rng(seed(f"TP287:swap:{index}")),
            ),
        )
    ):
        raise ValueError("wrong stranger, group gain or seed")
    rng = np.random.default_rng(seed(f"TP287:swap-bootstrap:{index}"))
    means = gains[rng.integers(0, 27, (2000, 27))].mean(axis=1)
    lo = float(np.quantile(means, 0.025))
    sec = float(np.median(np.abs(seconds - seconds[donor])))
    if lo != row["lower"].item() or sec != row["mismatch"].item():
        raise ValueError("incorrect swap limit or duration difference")
    return lo, sec


def verify_swaps(folder, receipt, check):
    """Check every donor and vote in the released bank, without reading speech."""
    path = folder / "matched.npz"
    if (
        receipt["n"] != 200
        or receipt["resamples"] != 2000
        or receipt["components"] != 27
        or pin(path) != receipt["matched"]
    ):
        raise ValueError("incomplete swap receipt")
    with np.load(path, allow_pickle=False) as matched:
        g, folds, seconds = check_match(matched, receipt)
    digest = hashlib.sha256()
    limits, differences = [], []
    for i in range(200):
        check()
        file = folder / f"null-{i:03}.npz"
        digest.update(pin(file).encode())
        with np.load(file, allow_pickle=False) as row:
            lo, sec = check_swap(row, i, receipt["matched"], g, folds, seconds)
        limits.append(lo)
        differences.append(sec)
    calls = int(np.sum(np.asarray(limits) > 0))
    if (
        digest.hexdigest() != receipt["chain"]
        or receipt["false"] != calls
        or receipt["passed"] != (calls <= 10)
        or float(np.median(differences)) != receipt["medianAbsoluteMismatchSeconds"]
    ):
        raise ValueError("swap decision does not follow from saved forecasts")
    return calls


def align_text(keys, stamps, projected):
    """Match prospective rows to offline transcript keys, never by array position.

    Only the transcript embedding may cross this join. The bidirectional teacher
    targets in the text cache can contain future information.
    """
    verify_clock(keys, stamps)
    if (
        projected.ndim != 2
        or projected.shape[1] != 4
        or projected.dtype.kind not in "iu"
        or len(np.unique(projected[:, :2], axis=0)) != len(projected)
        or len(np.unique(keys[:, :2], axis=0)) != len(keys)
        or not len(keys)
    ):
        raise ValueError("invalid or repeated transcript key")
    lookup = {tuple(pair): i for i, pair in enumerate(projected[:, :2])}
    try:
        order = np.asarray(
            [lookup[tuple(pair)] for pair in keys[:, :2]], dtype=np.int64
        )
    except KeyError as exc:
        raise ValueError("missing partner segment") from exc
    clock = projected[order]
    if (
        not np.array_equal(clock[:, :3], keys[:, :3])
        or not np.array_equal(clock[:, 3], stamps // 4000)
        or not np.all(np.isin(clock[:, 3] - keys[:, 3], [0, 1]))
    ):
        raise ValueError("wrong transcript interval")
    return order
