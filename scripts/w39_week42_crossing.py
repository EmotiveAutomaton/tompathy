"""December 16 IP. Same within-stratum operator and fixed halves for simulations and reports."""
import numpy as np

COUNT16 = "3a5d50f664363a3e4f7c37d749ec5aca68dd88f32528da79cd5776e7027d92b3"
CELLS16 = (("NOTHING", 0., 0., 100), ("ONE-", -.3, 0., 100), ("ONE+", .3, 0., 100),
           ("TWO.1", 0., .1, 20), ("TWO.2", 0., .2, 20), ("TWO.4", 0., .4, 20),
           ("TWO.4+", .3, .4, 20))
NEG16 = ("SADNESS", "RAGE", "FEAR", "DISGUST", "SHAME")
LOADING = dict(zip(NEG16, (.8, .7, .6, .5, .4), strict=True))


def direction16(interval):
    if not interval:
        return 0
    return int(interval["lo"] > 0) - int(interval["hi"] < 0)


def opposite(table, names):
    signs = {key: direction16(table[key]["interval"]) for key in names}
    return [(a, b) for a in names if signs[a] == 1 for b in names if signs[b] == -1]


def simple16(op, y, group, readings, controls, check, cluster=None):
    """Keep each fit separate, including for the planted-pair check."""
    result = {}
    for key, reading in readings.items():
        check()
        predictors = np.column_stack([reading, *controls.values()])
        fit = op.run(y, predictors, group, cluster=cluster, x_names=[key, *controls], linear=False)
        value = None if fit["void"] else fit["coef"][key]
        if value and not np.isfinite(list(value.values())).all():
            raise ArithmeticError("Invalid interval")
        result[key] = dict(interval=value, counts=fit["counts"], reason=fit["reason"])
    return result


def cross_half(op, mask, y, group, readings, controls, check, cluster=None):
    return simple16(op, y[mask], group[mask], {k: x[mask] for k, x in readings.items()},
                    {k: x[mask] for k, x in controls.items()}, check,
                    None if cluster is None else cluster[mask])


def made16(op, half, group, eligible, rate, beta, typed, seed, check, *, turn=None, cluster=None):
    from scipy.special import expit

    rng = np.random.default_rng(seed)
    n = len(group)
    bad = rng.standard_normal(n)
    noise = {k: rng.standard_normal(n) for k in NEG16}
    readings = {k: LOADING[k]*bad + noise[k] for k in eligible}
    length = .3 * bad + rng.standard_normal(n)
    admin = rng.binomial(1, .1, n)
    levels = rng.standard_normal(int(group.max()) + 1)
    logit = (np.log(rate / (1 - rate)) + levels[group] + beta*bad
             + typed * (noise["SADNESS"] - noise["RAGE"]))
    y = rng.binomial(1, expit(logit))
    controls = dict(length=length, sender_admin=admin) if turn is None else dict(turn=turn)
    hits = []
    invalid = 0
    for side in (0, 1):
        fit = cross_half(op, half == side, y, group, readings, controls, check, cluster)
        invalid += sum(val["interval"] is None for val in fit.values())
        hits.append(set(opposite(fit, eligible)))
    confirmed = hits[0] & hits[1]
    return dict(anyPair=bool(confirmed), planted=("SADNESS", "RAGE") in confirmed, void=invalid)


def calibration_decision(rows):
    if [(x["cell"], x["n"]) for x in rows] != [(c, n) for c, _, _, n in CELLS16]:
        raise ValueError("Incomplete crossing calibration")
    clean = all(r["confirmed"] < 2 and r["voidFits"] == 0 for r in rows[:3])
    sizes = [r["typed"] for r in rows[3:] if r["beta"] == 0 and r["recovered"] >= 16]
    return dict(passed=bool(clean and sizes), smallest=min(sizes, default=None), cells=rows,
                calibrationRule="Under 2/100 in every null cell, recovery at least 16/20 at zero beta. "
                                "Void null fits cannot qualify.")


def calibrate16(op, dest, binding, half, group, eligible, rate, check, *, turn=None, cluster=None):
    import word_table_lane as lane
    import time

    if not 0 < rate < 1 or len(eligible) < 2 or set(half.tolist()) != {0, 1}:
        raise ValueError("Unsupported source shape")
    save = dest / "cal-progress.json"
    settings = dict(pin=binding, eligible=list(eligible), rate=float(rate), rows=len(group),
                    groups=len(np.unique(group)), clusters=len(np.unique(cluster)) if cluster is not None else None,
                    shape="turn" if turn is not None else "message", seed=0)
    state = lane.read(save) if save.exists() else dict(settings=settings, trials=[])
    if state["settings"] != settings:
        raise ValueError("Different calibration inputs")
    at = 0
    table = []
    for i, (cell, beta, t, n) in enumerate(CELLS16):
        rows = []
        for j in range(n):
            check()
            key = [i, j]
            if at == len(state["trials"]):
                start = time.monotonic()
                trial = made16(op, half, group, eligible, rate, beta, t, [0, i, j], check,
                               turn=turn, cluster=cluster)
                state["trials"].append(dict(key=key, seconds=time.monotonic()-start, **trial))
                lane.write(save, state)
            row = state["trials"][at]
            if row["key"] != key:
                raise ValueError("Incomplete calibration ledger")
            rows.append(row)
            at += 1
        table.append(dict(cell=cell, beta=beta, typed=t, n=n,
                          confirmed=sum(a["anyPair"] for a in rows),
                          recovered=sum(a["planted"] for a in rows),
                          voidFits=sum(a["void"] for a in rows)))
    if at != len(state["trials"]):
        raise ValueError("Unregistered extra draws")
    return dict(calibration_decision(table), settings=settings, progressPin=lane.pin(save),
                trialSeconds=sum(a["seconds"] for a in state["trials"]))


def answer_unit(w, root, check, name):
    import word_table_lane as lane
    from rapid_gpu import require_pin
    from w39_week42_r44_pairs import operator

    count = root / "TP199-count.json"
    require_pin(count, COUNT16)
    receipt = lane.read(count)
    info = receipt["result"]
    if not info["opened"] or receipt["packetPin"] != SHEET16:
        raise ValueError("Talk support gate has not opened")
    require_pin(root / "capped.npz", info["panelPin"])
    op, qual = operator(w, "spark")
    if qual != "4ffea96417068f6f64c1585d4503a5f434b4d971d10fa091b00eff8dcb1342a6":
        raise ValueError("Qualification changed")
    with np.load(root / "capped.npz", allow_pickle=False) as z:
        y, group, half = z["y"], z["group"], z["half"]
        eligible = info["eligible"]
        if name == "TP199-cal":
            data = calibrate16(op, root, COUNT16, half, group, eligible, float(y.mean()), check)
            return dict(data, qualificationPin=qual, countPin=COUNT16)
        reads = dict(zip(CHANNELS16, z["ten"].T, strict=True))
        controls = dict(length=z["length"], sender_admin=z["admin"])
        rage = z["rage"]
    cal = root / "TP199-cal.json"
    cal_result = lane.read(cal)["result"]
    require_pin(root / "cal-progress.json", cal_result["progressPin"])
    if cal_result["countPin"] != COUNT16 or calibration_decision(cal_result["cells"])["passed"] != cal_result["passed"]:
        raise ValueError("Calibration binding differs")
    meta = dict(qualificationPin=qual, calPin=lane.pin(cal), countPin=COUNT16)
    if name == "TP199-rage":
        meta["confirmPin"] = lane.pin(root / "TP199-confirm.json")
        out = cross_half(op, y, rage, group, reads, controls, check)
        return dict(meta, rows=int(y.sum()), addressees=len(np.unique(group[y])), fits=out)
    if name not in ("TP199-find", "TP199-confirm"):
        raise ValueError("Unknown unit")
    first = name == "TP199-find"
    saved = root / "find-private.json"
    if not first:
        prior = lane.read(root / "TP199-find.json")["result"]
        require_pin(saved, prior["privatePin"])
        if prior["calPin"] != meta["calPin"]:
            raise ValueError("Discovery inputs differ")
    mask = half == (0 if first else 1)
    fits = cross_half(op, mask, y, group, reads, controls, check)
    pairs = opposite(fits, eligible)
    # Withhold discovery-only candidate identities from the public receipt.
    other = {k: v for k, v in fits.items() if k not in NEG16}
    data = dict(meta, rows=int(mask.sum()), addressees=len(np.unique(group[mask])),
                other=other, voidFits=sum(v["interval"] is None for v in fits.values()))
    if first:
        lane.write(saved, fits)
        return dict(data, found=len(pairs), privatePin=lane.pin(saved))
    initial = lane.read(saved)
    both = sorted(set(pairs) & set(opposite(initial, eligible)))
    named = sorted({k for pair in both for k in pair})
    lane.write(root / "confirmation-private.json", fits)
    return dict(data, confirmed=both, found=prior["found"], passedCalibration=cal_result["passed"],
                confirmedFits={k: [initial[k], fits[k]] for k in named},
                privatePin=lane.pin(root / "confirmation-private.json"),
                findPin=lane.pin(root / "TP199-find.json"),
                word="more than one number, confirmed" if both and cal_result["passed"] else "could not say")

