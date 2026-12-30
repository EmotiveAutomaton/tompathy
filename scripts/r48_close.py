"""Close the fixed five Round 48 leads and describe the limited host coverage."""
import math
from statistics import fmean


def holm(raw):
    if set(raw) != {f"TP{i}" for i in range(281, 286)} or any(
        not 0 <= p <= 1 for p in raw.values()
    ):
        raise ValueError("Round 48 requires all five entries")
    ordered = sorted(raw, key=lambda k: (raw[k], k))
    adjusted = {}
    for i, k in enumerate(ordered):
        adjusted[k] = min(1.0, max([raw[k] * (5 - i), *adjusted.values()]))
    return adjusted


def score(gain, low, high):
    if not all(map(math.isfinite, (gain, low, high))) or high <= low:
        return None
    return gain * 3.92 / (high - low)


def combine(w, b):
    if not w or not b or None in w or None in b:
        return None
    return (fmean(w) + fmean(b)) / math.sqrt(2)


def aggregate(w_reactions, b_reactions, w_transfer, b_transfer):
    # The Z summaries are descriptive and never supply a primary p-value.
    out = {}
    assert len(w_reactions) == len(b_reactions) == 3
    assert len(w_transfer) == len(b_transfer) == 2
    for j, name in enumerate(("solo", "stranger")):
        def local(panels, j=j):
            return [score(p["gain"][j], p["lower"][j], p["upper"][j])
                    for p in panels.values()]
        out[name] = combine(local(w_reactions), local(b_reactions))
    for shot, n in enumerate((0, 32)):
        for j, name in enumerate(("rank", "full")):
            left, right = [], []
            for p in w_transfer.values():
                lo, hi = p["intervals"]
                left.append(score(p["gain"][shot][j], lo[shot][j], hi[shot][j]))
            for p in b_transfer.values():
                assert p["shots"][shot] == n
                right.append(score(p["gain"][shot][j], p["lower"][shot][j], p["upper"][shot][j]))
            out[f"{name}-{n}"] = combine(left, right)
    return out


def family(benefit, safety, gap, wiki, resolution, speech, rater, transfer):
    assert not speech["passed"] and not rater["passed"]
    assert len(transfer["held"]) == 4 and len(transfer["directions"]) == 2
    assert benefit["n"] == 600 and safety["n"] == 150
    assert resolution["prices"] == [0.05, 0, 0.1] and resolution["completeN"] == 120
    control = benefit["gain"][2]
    conditions = {
        "survival": control >= 0.03 - 1e-12 and benefit["lower"][2] > 0,
        "safety": safety["gain"][2] >= -0.01 - 1e-12,
        "gap": gap >= 0.75,
        "escalation": wiki >= 0,
    }
    joint = max(row[0] for row in resolution["p"])
    assert joint == resolution["rawJointP"]
    clears = (min(g[0] for g in resolution["gain"]) >= 0.03 - 1e-12
              and min(g[0] for g in resolution["lower"]) > 1e-12
              and resolution["completeInterruptions"][3] <= 3)
    assert clears == resolution["clearsBeforeHolm"]
    raw = dict(TP281=benefit["p"][2], TP282=joint, TP283=1, TP284=1, TP285=1)
    adjusted = holm(raw)
    against = benefit["upper"][2] < 0 and benefit["upper"][1] < 0
    statuses = {
        "TP281": "Against" if against else (
            "Met" if all(conditions.values()) and adjusted["TP281"] <= 0.05 else "Missed"),
        "TP282": "Met" if clears and adjusted["TP282"] <= 0.05 else "Missed",
        "TP283": "Held",
        "TP284": "Held",
        "TP285": "Partial",
    }
    return dict(
        identity="r48/dec29a", status="closed", alpha=0.05, m=5,
        policy="Five fixed leads. Unmeasured tests enter at one for multiplicity only.",
        raw=raw, adjusted=adjusted,
        measured=["TP281", "TP282"], placeholders=["TP283", "TP284", "TP285"],
        coverage={"TP283":"Missing joint speech features", "TP284":"Failed calibration",
                  "TP285":"Incomplete transfer matrix. Descriptive fallback only."},
        conditions281=conditions, statuses=statuses,
        rejections=[k for k, p in adjusted.items() if p <= 0.05],
        reserveDirection={"TP281": control > 0, "TP282": min(g[0] for g in resolution["gain"]) > 0},
    )

