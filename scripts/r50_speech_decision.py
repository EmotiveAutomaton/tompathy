"""Reduce the two required speech comparisons. Timing cannot replace a held result."""

import word_table_lane as lane
from r50_diagnostics import signed

UNITS = ["TP293-test", "TP296-C2"]


def run(root, out, name, check):
    check()
    audit = lane.read(root / "jan01a-w16-audit.json")
    assert audit["files"] == 73 and audit["schedules"] == 200
    pins = audit["receipts"]
    voice = signed(root, 16, "TP293-dual", pins["TP293-dual"])
    words = signed(root, 16, "TP293-distill", pins["TP293-distill"])
    timing = lane.read(root / "jan01a-w17-audit.json")
    assert timing["files"] == 12
    live = signed(root, 17, "TP293-live", timing["receipt"])
    assert voice["maps"] == words["maps"] and voice["inputs"] == words["inputs"]
    assert not words["exported"] and not live["service"]
    if name == "TP293-test":
        yoke = max(max(q["yokeP"]) for q in words["panels"].values())
        p = max(voice["maxP"], words["maxP"])
        valid = voice["minLower"] > 0 and words["minLower"] > 0
        return {
            "source": {**pins, "TP293-live": timing["receipt"]},
            "worstGain": voice["minimum"],
            "voiceLower": voice["minLower"],
            "voiceP": voice["maxP"],
            "textLower": words["minLower"],
            "textP": words["maxP"],
            "yokeP": yoke,
            "yokePrediction": yoke <= 0.005,
            "turnPrediction": voice["minimum"] >= 0.008,
            "p": p,
            "lowerBounds": valid,
            "holmReleased": False,
            "preliminary": valid and p <= 0.05,
            "timing": live["transport"]["passed"],
            "service": False,
        }
    assert name == "TP296-C2"
    path = out / "components/TP293-test.json"
    prior = lane.read(path)
    assert prior["plan"] == lane.pin(out / "plan.json")
    result = prior["result"]
    assert not result["preliminary"] and not result["yokePrediction"]
    return {
        "speech": lane.pin(path),
        "adapter": False,
        "weights": False,
        "transfer": False,
        "status": "withheld",
        "independent": "C1",
        "comparisons": 0,
    }
