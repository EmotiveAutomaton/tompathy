"""Outcome-blind response contrasts and separate TP278 polarity checks."""

import numpy as np


def differences(index, base, glass, controls):
    """Use the exact same (opening, response) keys in all representations."""
    ix = np.asarray(index)
    if ix.ndim != 2 or ix.shape[1] != 2 or ix.dtype.kind not in "iu" or not len(ix):
        raise ValueError("Expected nonempty ordered pairs")
    if ix.min() < 0 or ix.max() >= len(base):
        raise ValueError("Unbound text index")
    result = []
    for x, width in ((base, 384), (glass, 38), (controls, 2)):
        x = np.asarray(x, dtype=np.float64)
        if x.shape != (len(base), width) or not np.isfinite(x).all():
            raise ValueError("Unmatched or invalid text bank")
        result.append(x[ix[:, 1]] - x[ix[:, 0]])
    return tuple(result)


def binary(key):
    y = np.asarray(key, dtype=float)
    if y.ndim != 1 or not len(y) or not np.isin(y, (0, 1)).all():
        raise ValueError("Missing or unexpected binary outcome")
    return y


def wiki_sides(attack_on_first):
    """A matched pair has one attack. Higher remains favorable on both sides."""
    a = binary(attack_on_first)
    return np.column_stack((1 - a, a)).reshape(-1)


def survey_options(nonmatching, sizes):
    """Keep the full set of nonmatching options, including multiple positives."""
    y, n = binary(nonmatching), np.asarray(sizes)
    if n.ndim != 1 or n.dtype.kind not in "iu" or np.any(n < 2) or n.sum() != len(y):
        raise ValueError("Incomplete menu")
    offsets = np.r_[0, np.cumsum(n.astype(np.int64))[:-1]]
    if not np.array_equal(np.add.reduceat(y, offsets), n - 1):
        raise ValueError("Expected exactly one matching option per menu")
    return y
