"""Optional in-memory, one-step approximation for the research timing test."""

from dataclasses import dataclass

import numpy as np

from cones import activation
from tompathy_engine.serve.r45_voice import NAMES


@dataclass(frozen=True)
class Trajectory:
    center: np.ndarray
    scale: np.ndarray
    weights: np.ndarray
    intercept: np.ndarray

    def __post_init__(self):
        for field, size in (
            ("center", (44,)),
            ("scale", (44,)),
            ("weights", (44, 10)),
            ("intercept", (10,)),
        ):
            a = np.array(getattr(self, field), dtype=float, copy=True)
            if a.shape != size or not np.isfinite(a).all():
                raise ValueError("Invalid trajectory parameters")
            a.setflags(write=False)
            object.__setattr__(self, field, a)
        if np.any(self.scale <= 0):
            raise ValueError("Invalid feature scales")

    def project(self, raw, previous):
        x = np.array([raw["voice26"][key] for key in NAMES[:22]], dtype=np.float32).astype(float)
        delta = x - previous if previous is not None else np.zeros_like(x)
        z = (np.concatenate([x, delta]) - self.center) / self.scale
        return x, delta, activation(z @ self.weights + self.intercept, 10)
