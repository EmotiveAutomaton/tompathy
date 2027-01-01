"""TP287 offline text head and paired component losses. No encoder, I/O or job launch."""

import json

import numpy as np
from r49_lock import seed
from scipy.optimize import minimize
from scipy.special import log_softmax, rel_entr, softmax

TEMPERATURE = 1.5
PENALTY = 0.001
ROUTES = ("discrete", "continuous")


def segments(lines, samples):
    """Match the registered transcript clock before any partner-based exclusions."""
    for index, line in enumerate(lines.splitlines()):
        if not line.strip():
            continue
        item = json.loads(line)
        text = item.get("transcript")
        start, end = float(item["start"]), float(item["end"])
        if (
            not isinstance(text, str)
            or not text.strip()
            or not (0 <= start < end and np.isfinite(end))
        ):
            continue
        a, b = int(np.ceil(4 * start)), int(np.floor(4 * end))
        if a >= b:
            yield "short", None
        elif b > samples // 4000:
            yield "pastEnd", None
        else:
            yield "used", (index, a, b, text)


def clocks(keys):
    """Share computation for coincident ticks without merging distinct text segments."""
    if (
        keys.ndim != 2
        or keys.shape[1] != 3
        or not len(keys)
        or keys.dtype.kind not in "iu"
        or (keys < 0).any()
        or (keys[:, 1] >= keys[:, 2]).any()
        or (keys[1:, 0] <= keys[:-1, 0]).any()
    ):
        raise ValueError("invalid transcript addresses")
    unique, inverse = np.unique(
        np.concatenate([np.arange(a, b) for _, a, b in keys]), return_inverse=True
    )
    lengths = keys[:, 2] - keys[:, 1]
    return unique, np.split(inverse.ravel(), np.cumsum(lengths)[:-1])


def validate(y, route):
    if route not in ROUTES or y.ndim != 2 or not y.size or not np.isfinite(y).all():
        raise ValueError("invalid target matrix")
    if route == "discrete" and (
        (y <= 0).any() or not np.allclose(y.sum(1), 1, rtol=0, atol=1e-10)
    ):
        raise ValueError("invalid target probabilities")


def targets(model, low, intervals, route):
    """Apply one previously chosen fold map. No selection on target rows."""
    from r49_cones import project

    coords = project(model, low)
    k = len(model["directions"])
    if not 0 < k <= coords.shape[1]:
        raise ValueError("invalid target dimension")
    if route == "discrete":
        logits = ((coords - model["mu"]) / model["scale"]) @ model["directions"].T
        ticks = softmax(logits / TEMPERATURE, axis=1)
    elif route == "continuous":
        ticks = coords[:, :k]
    else:
        raise ValueError("unverified route")
    result = np.stack([ticks[i].mean(0) for i in intervals])
    validate(result, route)
    return result


def components(groups):
    if groups.ndim != 1 or not len(groups):
        raise ValueError("missing connected components")
    _, index, n = np.unique(groups, return_inverse=True, return_counts=True)
    return 1.0 / (len(n) * n[index])


def objective(vector, features, truth, weights):
    """Temperature-scaled KL with an unpenalized intercept. Features are centered."""
    params = vector.reshape(features.shape[1] + 1, truth.shape[1])
    logp = log_softmax((features @ params[:-1] + params[-1]) / TEMPERATURE, axis=1)
    loss = TEMPERATURE**2 * (weights @ (truth * (np.log(truth) - logp)).sum(1))
    loss += PENALTY * 0.5 * np.sum(params[:-1] ** 2)
    diff = weights[:, None] * (np.exp(logp) - truth) * TEMPERATURE
    grad = np.vstack([features.T @ diff + PENALTY * params[:-1], diff.sum(0)])
    return float(loss), grad.ravel()


def fit(x, y, groups, route, check):
    validate(y, route)
    if (
        x.ndim != 2
        or len(y) != len(groups)
        or len(x) != len(y)
        or not np.isfinite(x).all()
    ):
        raise ValueError("incomplete paired sample")
    weights = components(groups)
    center = weights @ x
    z = x - center
    constant = weights @ y
    check()
    if route == "continuous":
        lhs = z.T * weights
        coef = np.linalg.solve(
            lhs @ z + PENALTY * np.eye(z.shape[1]), lhs @ (y - constant)
        )
        offset = constant.copy()
        steps = 0
    else:
        start = np.zeros((x.shape[1] + 1, y.shape[1]))
        start[-1] = TEMPERATURE * np.log(constant)
        start[-1] -= start[-1].mean()

        def evaluate(vector):
            check()
            return objective(vector, z, y, weights)

        result = minimize(
            evaluate,
            start.ravel(),
            jac=True,
            method="L-BFGS-B",
            options={"gtol": 1e-8, "ftol": 1e-12, "maxiter": 500},
        )
        if not result.success or not np.isfinite(result.fun):
            raise ArithmeticError("text projection did not converge")
        params = result.x.reshape(start.shape)
        coef, offset = params[:-1], params[-1]
        steps = int(result.nit)
    return {
        "center": center,
        "coef": coef,
        "offset": offset,
        "constant": constant,
        "steps": steps,
    }


def predict(model, x, route):
    value = (x - model["center"]) @ model["coef"] + model["offset"]
    head = softmax(value / TEMPERATURE, axis=1) if route == "discrete" else value
    validate(head, route)
    return np.broadcast_to(model["constant"], head.shape), head


def loss(y, pred, route):
    validate(y, route)
    validate(pred, route)
    if y.shape != pred.shape:
        raise ValueError("unpaired forecasts")
    if route == "discrete":
        return rel_entr(y, pred).sum(1)
    return ((y - pred) ** 2).mean(1)


def fold_model(x, y, groups, folds, fold, route, check):
    if (
        fold not in range(5)
        or set(folds) != set(range(5))
        or len(folds) != len(x)
        or len(y) != len(x)
        or len(groups) != len(folds)
        or len(set(zip(groups, folds, strict=True))) != len(set(groups))
    ):
        raise ValueError("invalid component assignment")
    test = folds == fold
    model = fit(x[~test], y[~test], groups[~test], route, check)
    baseline, head = predict(model, x[test], route)
    return {**model, "index": np.flatnonzero(test), "baseline": baseline, "head": head}


def replay(saved, x, y, groups, folds, fold, route):
    """Reproduce the forecasts without rerunning the fit or redefining the baseline."""
    test = folds == fold
    index = np.flatnonzero(test)
    if (
        not np.array_equal(saved["index"], index)
        or np.intersect1d(groups[test], groups[~test]).size
    ):
        raise ValueError("changed held components")
    weights = components(groups[~test])
    for key, value in (
        ("constant", weights @ y[~test]),
        ("center", weights @ x[~test]),
    ):
        if not np.allclose(saved[key], value, atol=1e-12, rtol=0):
            raise ValueError("training moment mismatch")
    results = []
    for name, values in zip(
        ("baseline", "head"), predict(saved, x[test], route), strict=True
    ):
        if not np.allclose(saved[name], values, atol=1e-12, rtol=0):
            raise ValueError("saved forecast mismatch")
        results.append(loss(y[test], values, route))
    pair = np.column_stack(results)
    mean = components(groups[test]) @ pair
    return pair, {
        "held": int(test.sum()),
        "groups": len(set(groups[test])),
        "k": y.shape[1],
        "baseline": float(mean[0]),
        "head": float(mean[1]),
        "steps": int(saved["steps"]),
    }


def paired_summary(pairs, groups):
    if (
        pairs.shape != (len(groups), 2)
        or not np.isfinite(pairs).all()
        or len(set(groups)) < 2
    ):
        raise ValueError("missing paired observations")
    means = np.stack([pairs[groups == g].mean(0) for g in np.unique(groups)])
    diff = means[:, 0] - means[:, 1]
    rng = np.random.default_rng(seed("TP287-cones-and-words:projection:paired"))
    sampled = diff[rng.integers(len(means), size=(2000, len(means)))].mean(1)
    return {
        "components": len(means),
        "segments": len(groups),
        "baseline": float(means[:, 0].mean()),
        "head": float(means[:, 1].mean()),
        "gain": float(diff.mean()),
        "ci95": np.quantile(sampled, [0.025, 0.975]).tolist(),
        "resamples": 2000,
    }
