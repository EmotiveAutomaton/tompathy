"""Within-wave rating shuffles and joint channel rotations for the original life-event impact test."""

from pathlib import Path

import numpy as np
import week_spark as fit
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_nulls import heads
from scipy.special import expit
from scipy.stats import spearmanr
from w39_cards import CHANNELS
from w39_frozen import REG
from w39_source import WAVES
from w39_waves import frozen
from w39_week42_cards import old_panels
from w39_week42_event_shuffles import OPERATOR_PIN, donors
from w39_week42_loss_bands import band_row
from w39_week42_parent_pairs import PARENTS, signed


def measure(week, unit, check):
    import op_own_cross as op

    path = week / "cards/TP94h/result.json"
    require_pin(path, PARENTS["TP163-TP94h"])
    require_pin(Path(op.__file__), OPERATOR_PIN)
    require_pin(fit.ROOT / "registration.json", REG)
    channel_path = fit.MODELS / "channels.npz"
    channel_pin = lane.read(fit.ROOT / "registration.json")["models"]["channels.npz"]
    require_pin(channel_path, channel_pin)
    indices = [CHANNELS.index(k) for k in ("PLAY", "SADNESS")]
    with np.load(channel_path, allow_pickle=False) as f:
        if list(f["active"]) != list(range(9)) or max(indices) >= 9:
            raise ValueError("PLAY and SADNESS must be active original directions")
        weights = f["parameters"][:-1, indices].T
        bias = f["parameters"][-1, indices]
    rows, data = frozen(week, WAVES, ("x", "ten"), check)
    pos = [i for i, r in enumerate(rows) if r["kind"] == "event"]
    events = [rows[i] for i in pos]
    people, ids, first, _, binding = old_panels(week, "waves-events")
    if ids.tolist() != [r["id"] for r in events] or people.tolist() != [r["writer"] for r in events]:
        raise ValueError("Event writer or row order differs")
    x = data["x"][pos].astype(float)
    observed = data["ten"][pos][:, indices]
    if not np.allclose(expit(x @ weights.T + bias), observed, atol=1e-5, rtol=0):
        raise ValueError("Original channel heads did not reproduce")
    y = np.array([float(r["impact"]) if r["impact"] not in (None, "") else np.nan for r in events])
    if (abs(y[np.isfinite(y)]) > 10).any():
        raise ValueError("Impact outside the observed scale")
    val = signed(first)
    delta = observed[:, 0] - observed[:, 1]
    wave = np.asarray([r["wave"] for r in events])
    old = lane.read(path)
    replay = {}
    for j, (label, reading) in enumerate((("signed", val), ("channels", delta))):
        good = np.isfinite(y) & np.isfinite(reading)
        recorded = old["tables"]["result"]["pairs"][j]
        observed_r = float(spearmanr(reading[good], y[good]).statistic)
        if int(good.sum()) != recorded["n"]:
            raise ValueError("Original impact count differs")
        replay[label] = {"original": recorded["own"], "reproduced": observed_r, "texts": int(good.sum()),
                         "writers": len(set(people[good])), "matches": bool(np.isclose(observed_r, recorded["own"], rtol=0, atol=1e-8))}
    pins = {"parent": lane.pin(path), "operator": OPERATOR_PIN, "channels": channel_pin,
            "readers": binding, "frozen": lane.pin(week / "jobs/Q37" / WAVES / "done.json")}
    draws = []
    folder = week / "cards" / unit
    for i in range(200):
        check()
        dest = folder / f"draw-{i:03}.json"
        if dest.exists():
            d = lane.read(dest)
            if d["pins"] != pins or d["draw"] != i:
                raise ValueError("Impact control checkpoint differs")
        else:
            rated = val[donors(wave, i, unit=unit)]
            shuffled = op.run(np.column_stack((rated, delta)), y[:, None], [(0, 0), (1, 0)], people, B=2000, seed=23)
            ci = shuffled["pairs"][0]["own_lo"]
            if ci is None:
                raise ValueError("Original impact rule is undefined on the shuffled data")
            rotated = expit(x @ heads(weights, unit, "rot", i).T + bias)
            test = rotated[:, 0] - rotated[:, 1]
            band_stat = float(spearmanr(test, y, nan_policy="omit").statistic)
            d = {"pins": pins, "draw": i, "positiveLowerLimit": bool(ci > 0), "rotatedCorrelation": band_stat}
            lane.write(dest, d)
        draws.append(d)
        lane.write(folder / "progress.json", {"at": lane.now(), "draws": i + 1, "total": 200})
    lo, hi = np.percentile([d["rotatedCorrelation"] for d in draws], [2.5, 97.5])
    passes = sum(d["positiveLowerLimit"] for d in draws)
    return {"unit": unit, "pins": pins, "replay": replay, "draws": 200,
            "rating": {"met": passes, "share": passes / 200, "void": passes > 20},
            "channels": band_row(replay["channels"]["original"], lo, hi), "limit": old["limit"],
            "method": "Move a whole signed rating to a different event within the same wave, preserving the parent's 2,000 writer resamples and positive lower-limit rule. Rotate PLAY and SADNESS jointly for the separate channel difference, keeping both original intercepts."}
