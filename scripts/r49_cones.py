"""TP287 temporal direction fits. All input transforms are learned on fit ticks alone."""

import json

import numpy as np
import r49_discovery as discovery
import r49_rays as rays
from r49_lock import seed
from scipy.special import softmax
from sklearn.covariance import LedoitWolf
from sklearn.utils.extmath import randomized_svd

ROLES = ("fit", "tune", "test")
RIVALS = ("full", "smooth4")


class InsufficientPanel(ValueError):
    """A recorded lack of observations or geometric support. Never a negative finding."""


def basis(a, width, purpose):
    if min(a.shape) <= width:
        raise InsufficientPanel("too few rows for temporal reduction")
    _, _, vt = randomized_svd(
        a, n_components=width, n_iter=3, random_state=seed(purpose) % (2**32)
    )
    return vt.T.astype(float)


def transform(train, purpose, check):
    """Oblique upper-layer + formant erasure. Return the reusable affine map."""
    lo, hi, raw = (np.asarray(train[k], float) for k in ("low", "high", "form"))
    if (
        len(lo) != len(hi)
        or raw.shape != (len(lo), 3)
        or not all(np.isfinite(v).all() for v in (lo, hi, raw))
    ):
        raise ValueError("invalid signed frame matrix")
    form = raw.copy()
    for j in range(3):
        ok = form[:, j] > 0
        if not ok.any():
            raise InsufficientPanel("missing training formant")
        form[~ok, j] = np.median(form[ok, j])
    check()
    center = lo.mean(0)
    x = lo - center
    y = hi - hi.mean(0)
    lower = basis(x, 128, purpose + ":lower")
    check()
    high = basis(y, 32, purpose + ":upper")
    check()
    low = x @ lower
    nuisance = np.column_stack((y @ high, form))
    nuisance -= nuisance.mean(0)
    nuisance /= nuisance.std(0).clip(1e-8)
    cross = low.T @ nuisance / len(low)
    metric = LedoitWolf(assume_centered=True).fit(low).covariance_
    if np.linalg.matrix_rank(metric) < len(metric):
        raise InsufficientPanel("singular training metric")
    dual = np.linalg.solve(metric, cross)
    projection = (
        np.eye(128) - dual @ np.linalg.pinv(cross.T @ dual, rcond=1e-12) @ cross.T
    )
    residual = low @ projection
    # No division by singular values or ZCA. Fit only the training residual span.
    axes = basis(residual, 16, purpose + ":residual")
    matrix = lower @ projection @ axes
    final = x @ matrix
    if np.linalg.matrix_rank(final) < 16:
        raise InsufficientPanel("insufficient residual dimension")
    error = float(np.max(np.abs(final.T @ nuisance / len(final))))
    if not np.isfinite(error) or error >= 1e-6:
        raise ValueError("training erasure failed its covariance check")
    return center, matrix, error


def project(model, low):
    return (np.asarray(low, float) - model["center"]) @ model["matrix"]


def estimate(parts, addresses, purpose, check):
    if set(parts) != set(ROLES) or set(addresses) != set(ROLES):
        raise ValueError("incomplete split")
    center, matrix, error = transform(parts["fit"], purpose, check)
    fitted = {"center": center, "matrix": matrix}
    panels = []
    for role in ROLES:
        points = addresses[role]
        x = project(fitted, parts[role]["low"])
        if len(x) != len(points) or points.shape != (len(x), 4):
            raise ValueError("mismatched clock keys")
        panels.append(
            (x, points[:, 2], None if (points[:, 3] == -1).all() else points[:, 3])
        )
    if len(np.unique(panels[-1][1])) < 2:
        raise InsufficientPanel("fewer than two evaluation components")
    fit = parts["fit"]
    try:
        model, result = discovery.fit_and_evaluate(
            panels[0], fit["voiced"], fit["burst"], panels[1], panels[2], purpose, check
        )
    except ValueError as exc:
        if str(exc) in {
            "not enough voiced peaks",
            "rank-deficient fit",
            "no eligible directions",
            "singular fitted logistic-normal rival",
            "insufficient finite training or tuning data",
        }:
            if not all(np.isfinite(panel[0]).all() for panel in panels):
                raise
            raise InsufficientPanel(str(exc)) from exc
        raise
    result.update(
        erasureError=error,
        fitRows=len(panels[0][0]),
        tuneRows=len(panels[1][0]),
        fitVoiced=int(fit["voiced"].sum()),
    )
    held = model.encode(panels[-1][0])
    return dict(
        **fitted,
        mu=model.mean,
        scale=model.scale,
        directions=model.directions,
        held=held,
        details=json.dumps(result, sort_keys=True, allow_nan=False),
    )


def verify_grid(summary):
    grid = summary["grid"]
    if [(m, k) for m, k, _, _ in grid] != [
        (m, k) for k in rays.SIZES for m in rays.METHODS
    ]:
        raise ValueError("incomplete search grid")
    eligible = [row for row in grid if row[3] == "fit"]
    if not eligible or not np.isfinite([q[2] for q in eligible]).all():
        raise ValueError("invalid tuning scores")
    winner = max(eligible, key=lambda row: row[2])
    if winner[:2] != [summary["method"], summary["k"]]:
        raise ValueError("unexpected selected model")
    observed = np.asarray(summary["observed"])
    if (
        observed.shape != (3,)
        or not np.isfinite(observed).all()
        or summary["bootstrap"] != 2000
    ):
        raise ValueError("malformed observed support")
    call = bool(observed[1] > 0.35)
    for name in RIVALS:
        rival = summary["rivals"][name]
        ref = np.asarray(rival["clouds"])
        lower = np.asarray(rival["conditional95"])
        gain = observed - np.asarray(rival["q95"])
        if (
            ref.shape != (25, 3)
            or not np.isfinite(ref).all()
            or rival["rank"] != (summary["k"] - 1 if name == "full" else 4)
            or lower.shape != (2, 3)
            or not np.isfinite(lower).all()
            or not np.allclose(
                np.quantile(ref, 0.95, axis=0), rival["q95"], rtol=0.0, atol=1e-12
            )
            or not np.allclose(rival["gain"], gain, rtol=0.0, atol=1e-12)
            or rival["win"] != bool((gain > 0).all() and (lower[0] > 0).all())
        ):
            raise ValueError("invalid rival panel")
        call = call and rival["win"]
    if call != summary["call"]:
        raise ValueError("inconsistent conjunction")


def replay(record, parts, addresses, draw_key):
    """Verify the saved projection without a refit. Bootstrap whole components."""
    summary = json.loads(np.asarray(record["details"]).item())
    held = record["held"]
    if not np.all(np.isfinite(held)) or not (held > 0).all():
        raise ValueError("invalid simplex")
    if summary["unselected"] != len(addresses["test"]) or held.shape != (
        summary["unselected"],
        summary["k"],
    ):
        raise ValueError("dropped or relabeled test ticks")
    verify_grid(summary)
    if not 0 <= summary["erasureError"] < 1e-6:
        raise ValueError("invalid residual covariance")
    coords = project(record, parts["test"]["low"])
    logits = ((coords - record["mu"]) / record["scale"]) @ record["directions"].T
    if not np.allclose(softmax(logits, axis=1), held, atol=1e-12, rtol=0.0):
        raise ValueError("projection replay mismatch")
    groups = addresses["test"][:, 2]
    stats = discovery.clustered(held, groups, np.random.default_rng(seed(draw_key)))
    if not np.allclose(stats[0], summary["observed"], rtol=0.0, atol=1e-12):
        raise ValueError("statistic replay mismatch")
    rivals = summary["rivals"]
    # The coefficients stay local. The only public fields are summary statistics.
    return {
        "groups": np.unique(groups),
        "ticks": len(held),
        "k": summary["k"],
        "method": summary["method"],
        "observed": stats,
        "q95": np.array([rivals[n]["q95"] for n in RIVALS]),
        "median": np.median(rivals["full"]["clouds"], axis=0),
        "call": summary["call"],
        "available": True,
        "erasureError": float(summary["erasureError"]),
    }


def inference(gain):
    """One-sided centered comparisons with plus-one correction, never a Holm seal."""
    if gain.shape[0] != 2001 or not np.isfinite(gain).all():
        raise ValueError("incomplete whole-component bootstrap")
    intervals = np.quantile(gain[1:], [0.025, 0.975], axis=0)
    p = (1 + np.sum(gain[1:] - gain[0] >= gain[0], axis=0)) / 2001
    return {"estimate": gain[0].tolist(), "ci95": intervals.tolist(), "p": p.tolist()}


def summarize(panels, halves):
    """Weight folds by independent component count. Never pool mismatched ray labels."""
    if set(panels) != {(f, h) for f in range(5) for h in halves}:
        raise ValueError("incomplete outer grid")
    missing = {
        f"{f}-{h}": r["reason"] for (f, h), r in panels.items() if not r["available"]
    }
    if missing:
        return {
            "status": "incomplete",
            "missing": missing,
            "scoredFolds": len(panels) - len(missing),
        }
    seen = set()
    weight = []
    for f in range(5):
        groups = panels[f, halves[0]]["groups"]
        if len(groups) < 2 or seen.intersection(groups):
            raise ValueError("invalid independent groups")
        seen.update(groups.tolist())
        for h in halves:
            row = panels[f, h]
            if not np.array_equal(groups, row["groups"]):
                raise ValueError("script halves have different components")
            weight.append(len(groups))
    order = [panels[f, h] for f in range(5) for h in halves]

    def mean(name):
        return np.average(np.stack([q[name] for q in order]), axis=0, weights=weight)

    stats = mean("observed")
    ref = mean("q95")
    rivals = {k: inference(stats - ref[i]) for i, k in enumerate(RIVALS)}
    full_median = inference(stats - mean("median"))
    win = bool(
        stats[0, 1] > 0.35
        and all(
            min(v["ci95"][0]) > 0 and min(v["estimate"]) > 0 for v in rivals.values()
        )
    )
    reverse = bool(full_median["ci95"][1][0] < 0)
    assert not (win and reverse)
    status = "supported" if win else ("against" if reverse else "inconclusive")
    return {
        "status": status,
        "groups": len(seen),
        "ticks": sum(q["ticks"] for q in order),
        "fittedSizes": [q["k"] for q in order],
        "methods": [q["method"] for q in order],
        "allAtLeastEight": all(q["k"] >= 8 for q in order),
        "jointCalls": sum(int(q["call"]) for q in order),
        "estimates": stats[0].tolist(),
        "ci95": np.quantile(stats[1:], [0.025, 0.975], axis=0).tolist(),
        "contrasts": rivals,
        "versusFullMedian": full_median,
        "largestP": max(max(v["p"]) for v in rivals.values()),
        "erasureError": max(q["erasureError"] for q in order),
    }
