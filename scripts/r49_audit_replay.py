"""Independent checks of TP287 uncertainty from fixed forecasts after release."""

import numpy as np
from r49_lock import seed


def same(value, expected):
    if np.shape(value) != np.shape(expected) or not np.allclose(
        value, expected, rtol=0, atol=1e-12
    ):
        raise ValueError("paired estimate does not replay")


def paired(difference, groups, key, receipt):
    """Each resampled block is one actor, word or conversation component."""
    labels = np.asarray(groups).tolist()
    unique = list(dict.fromkeys(labels))
    if (
        difference.ndim != 2
        or len(difference) != len(labels)
        or not np.isfinite(difference).all()
        or receipt["n"] != len(labels)
        or receipt["groups"] != len(unique)
    ):
        raise ValueError("invalid comparison denominator or nonfinite contrast")
    if len(unique) < 2:
        if receipt["gain"] is not None or "ci95" in receipt:
            raise ValueError("an interval requires multiple groups")
        return
    means = np.stack([difference[groups == group].mean(0) for group in unique])
    same(receipt["gain"], means.mean(0))
    rng = np.random.default_rng(seed(f"TP287-infoloss-audit:bootstrap:{key}"))
    resampled = rng.integers(len(unique), size=(2000, len(unique)))
    scores = means[resampled].mean(1)
    same(receipt["ci95"], np.percentile(scores, [2.5, 97.5], axis=0))


def categorical(logp, y, groups, key, receipt, votes=None):
    correct = (logp.argmax(2) == y[:, None]).astype(float)
    target = logp[np.arange(len(y)), :, y]
    for values, label, column in (
        (correct, "accuracy", "pairedAccuracy"),
        (target, "log", "pairedLog"),
    ):
        paired(values[:, 1:] - values[:, :1], groups, key + ":" + label, receipt[column])
    if votes is not None:
        if np.any(votes < 0) or np.any(votes.sum(1) <= 0):
            raise ValueError("invalid listener vote weights")
        scores = np.einsum("nac,nc->na", logp, votes / votes.sum(1, keepdims=True))
        paired(scores[:, 1:] - scores[:, :1], groups, key + ":ratings", receipt["pairedVoiceLog"])


def partner(scores, groups, receipt):
    if scores.shape != (receipt["used"], 5) or len(set(groups)) != receipt["groups"]:
        raise ValueError("partner coverage mismatch")
    paired(scores[:, 1:] - scores[:, :1], groups, "partner:cheap", receipt["gainOverWordCounts"])
    paired(scores[:, 2:] - scores[:, 1:2], groups, "partner:raw", receipt["gainOverRaw"])
