"""Shared action coordinates. A column name alone is not an empirical label."""

import numpy as np

CORE = ("SEEKING", "PLAY", "CARE", "LUST", "SADNESS", "RAGE", "FEAR", "SHAME", "DISGUST", "PRIDE")
SECONDARY = CORE + ("SURPRISE", "RELIEF", "PAIN")
NEEDS = ("competence", "status", "belonging", "meaning", "stress", "body")


def activation(raw, k):
    x = np.asarray(raw, dtype=np.float64)
    if k not in (10, 13) or x.shape[-1] != k or not np.isfinite(x).all():
        raise ValueError("A finite ten- or thirteen-channel projection is required")
    z = np.exp(x - np.max(x, axis=-1, keepdims=True))
    return z / z.sum(axis=-1, keepdims=True)
