import numpy as np
from w39_week42_pleasantness import measure as parent


def contrasts(series, mass):
    keys = [k for k in series if k != "all"]
    counts = np.stack([mass[k] for k in keys])
    if len(keys) != 7 or not np.array_equal(counts.sum(0), mass["all"]):
        raise ValueError("Missing feeling reports")
    within = np.average(np.stack([series[k] for k in keys]), axis=0, weights=counts)
    result = {}
    for k, s in [
        ("within", within),
        ("pooled", series["all"]),
        ("difference", series["all"] - within),
    ]:
        if not np.isfinite(s).all():
            raise ValueError("Undefined paired rank draw")
        lo, hi = np.quantile(s[1:], [0.025, 0.975])
        result[k] = {"est": float(s[0]), "lo": float(lo), "hi": float(hi)}
    return result


def measure(week, check):
    return parent(week, check, contrast=True)
