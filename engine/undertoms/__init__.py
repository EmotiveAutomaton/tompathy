"""Opt-in research fixture. No learned speaker labels, persistence or model calls."""

from collections import deque
import json

import numpy as np
from cones import activation, CORE, NEEDS
from tompathy_engine.serve.r45_voice import Stream as CueStream

PRISM = ("#F34B46", "#FF821E", "#FFBC00", "#FFE461", "#94D852",
         "#18BA97", "#37C4EE", "#437BEE", "#7767D9", "#C564C3")
PROMPTS = (
    "Offer a concrete next step. Leave the choice open.",
    "Pause briefly. State the two options in one sentence.",
    "Keep the next sentence short and check the practical constraint.",
)


def project(current, previous):
    """Transparent timing fixture, deliberately separate from an empirical decoder."""
    v = current["voice26"]
    cues = np.array([current["channels"][name] for name in CORE], dtype=float)
    signal = np.array([v["level"], v["pitchHz"] / 450., v["voiced"], v["warmth"],
                       v["quiet"], v["pitchSlope"] / 450., v["peak"],
                       v["crossings"], v["levelSpread"], v["flatness"]])
    delta = signal - previous if previous is not None else np.zeros_like(signal)
    return signal, delta, activation(cues + delta, 10)


def frame(raw, recent, trajectory=None):
    """Read the current quarter-second and at most three completed frames."""
    previous = recent[-1][0] if recent else None
    projector = project if trajectory is None else trajectory.project
    signal, delta, p = projector(raw, previous)
    current = (signal, p)
    window = np.array([q for _, q in (*recent, current)])
    rest = float(window[:-1, 0].mean()) if recent else None
    # Stress and body are unavailable from this fixture. Keep missing cues explicit.
    bands = {key: raw["needs"].get(key.capitalize()) for key in NEEDS}
    prompt = PROMPTS[1 if raw["flag"] else 2 if raw["planningLoad"] > 1 else 0]
    leads = window.argmax(1)
    reading = dict(
        kind="synthetic projection fixture", qualified=False, channelOrder=CORE,
        colors=PRISM, bands=bands, featureDelta=delta.tolist(), peak=window.max(0).tolist(),
        closing=p.tolist(), switches=int(np.count_nonzero(np.diff(leads))),
        seekingRest=rest, seekingDrop=None if rest is None else float(max(0, rest - p[0])),
        upstream=prompt,
    )
    if trajectory is not None:
        reading.update(
            kind="experimental continuous speech trajectory",
            channelOrder=[f"direction-{j+1}" for j in range(10)],
            seekingRest=None,
            seekingDrop=None,
        )
    return current, reading


class Stream(CueStream):
    def __init__(self, trajectory=None):
        super().__init__()
        self.trajectory = trajectory
        self.recent = deque(maxlen=3)

    def step(self, x, rate, words):
        event = super().step(x, rate, words)
        prefix, data = event.split(b"data: ", 1)
        raw = json.loads(data)
        state, raw["undertoms"] = frame(raw, self.recent, self.trajectory)
        self.recent.append(state)
        return prefix + b"data: " + json.dumps(
            raw, separators=(",", ":"), sort_keys=True, allow_nan=False
        ).encode() + b"\n\n"
