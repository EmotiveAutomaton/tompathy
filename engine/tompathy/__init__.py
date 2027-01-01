"""Fold-local SpeechConeText heads. No automatic weight or serving admission."""

from dataclasses import dataclass

import numpy as np
from cones import activation


@dataclass(frozen=True)
class SpeechConeText:
    weights: np.ndarray
    route: str

    def __post_init__(self):
        if (self.route not in ("S2", "S3") or self.weights.shape not in ((384, 10), (384, 13))
                or not np.isfinite(self.weights).all()):
            raise ValueError("Invalid projection")
        self.weights.setflags(write=False)

    def __call__(self, x):
        x = np.asarray(x, dtype=float)
        if x.shape[-1] != 384:
            raise ValueError("Wrong text encoder width")
        return activation(x @ self.weights, self.weights.shape[1])

    @classmethod
    def fit(cls, x, teacher, group, fit, tune, test, *, route, leakage, penalty=10.0):
        """Only the training subset contributes teacher targets to the fitted map."""
        group = np.asarray(group)
        x, teacher = np.asarray(x), np.asarray(teacher)
        masks = [np.asarray(m) for m in (fit, tune, test)]
        if any(m.dtype != bool or m.shape != group.shape or not m.any() for m in masks):
            raise ValueError("Three nonempty masks required")
        if not np.all(np.sum(masks, axis=0) == 1) or sum(
            len(np.unique(group[m])) for m in masks
        ) != len(np.unique(group)):
            raise ValueError("Speaker component leakage")
        if (not 0 <= leakage < .15 or not penalty > 0 or x.shape != (len(group), 384)
                or teacher.ndim != 2 or len(teacher) != len(group)):
            raise ValueError("Unqualified projection")
        a, p = x[masks[0]], teacher[masks[0]]
        if not np.all(p > 0) or not np.allclose(p.sum(1), 1):
            raise ValueError("Teacher must provide positive fractions")
        y = np.log(p)
        y -= y.mean(1, keepdims=True)
        return cls(np.linalg.solve(a.T @ a + penalty * np.eye(384), a.T @ y), route)
