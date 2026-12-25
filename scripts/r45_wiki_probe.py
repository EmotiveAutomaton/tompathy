"""Paired effects and independently pinned targets for Wikipedia probes."""

import hashlib

import numpy as np
import word_table_lane as lane
from r45_capacity import predict
from r45_tp258_in_domain import binary, loglik
from r45_tp258_layers import GRID, REGS, newton
from scipy.special import expit

REG = "22e90646c03230dd8c00fe1cb98ff38149adc445467fd11c8050916ca8fcfbb9"
PRIDE = "574e724abfdeafbe0ce067a495f21142cc0a557f9a560a1cf796ae816f1e8695"
RANKS = (8, 19, 38, 76, 152)
TAGS = ("minilm", "base", "qwen", "smol", "achievement", "affiliation", "power")


def read(root, name):
    return lane.read(root / "results" / (name + ".json"))["result"]


def states(root, tag, check):
    op = "TP258-wiki" if tag in TAGS[:4] else "TP258-motive-layers"
    record = read(root, op)
    enc = record["encoders"][tag]
    descriptor = read(root, "TP258-bind" if tag in TAGS[:4] else "TP258-motive-bind")[
        "encoders"
    ][tag]
    assert (
        record["order"] == read(root, "TP258-wiki")["order"]
        and enc["model"] == descriptor["weights"]
    )
    z = np.empty((record["n"], 2, enc["layers"], descriptor["width"]), np.float32)
    files = []
    ids = []
    for i in range(0, len(z), 8):
        if i % 10 == 0:
            check()
        p = root / "258-wiki" / tag / f"{i:06}.npz"
        with np.load(p, allow_pickle=False) as batch:
            x = batch["values"]
            assert z[i : i + 8].shape == x.shape and np.isfinite(x).all()
            z[i : i + 8] = x
            ids.extend(batch["ids"].tolist())
        files.append(lane.pin(p))
    assert hashlib.sha256("".join(files).encode()).hexdigest() == enc["pin"]
    assert len(set(ids)) == len(ids) == record["n"]
    return z, ids, enc["pin"]


def targets(w, root, z):
    base = w.parent / "week-20261122"
    source = base / "registration.json"
    pride = base / "verified-Q21-574e724abfde/receipt.json"
    assert lane.pin(source) == REG and lane.pin(pride) == PRIDE
    pins = lane.read(source)["models"]
    folder = base / "TP58-candidate-b/payload/models"
    fresh = w.parent / "readers/models/minilm"
    assert (
        lane.pin(fresh / "intake.json")
        == read(root, "TP258-bind")["encoders"]["minilm"]["manifest"]
    )
    for k in (
        "model.safetensors",
        "tokenizer.json",
        "config.json",
        "tokenizer_config.json",
    ):
        assert lane.pin(fresh / k) == pins["base/" + k] == pins["need/" + k]
    for name in ("channels.npz", "tags.npz"):
        assert lane.pin(folder / name) == pins[name]
    assert lane.pin(folder / "pride.npz") == lane.read(pride)["outputs"]["pride.npz"]
    a = z.reshape(-1, 384).astype(float)
    assert np.min(np.linalg.norm(a, axis=1)) > 0
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    with np.load(folder / "channels.npz", allow_pickle=False) as f:
        p = f["parameters"]
        c = np.tile(f["constants"], (len(a), 1))
        c[:, f["active"]] = expit(a @ p[:-1] + p[-1])
    with np.load(folder / "pride.npz", allow_pickle=False) as f:
        theta = f["theta"].ravel()
        c = np.column_stack((c, expit(a @ theta[:-1] + theta[-1])))
    with np.load(folder / "tags.npz", allow_pickle=False) as f:
        t = expit(a @ f["weights"].T + f["bias"])
    assert c.shape == (len(a), 10) and t.shape == (len(a), 19)
    return c.reshape(len(z), 2, 10), t.reshape(len(z), 2, 19)


def pair(x, ix):
    return (x[ix] - x[ix + 1]).reshape(len(ix), -1).astype(float)


def transform(x, train):
    z = x / np.maximum(np.sqrt(np.mean(x[train] ** 2, axis=0)), 1e-8)
    # The reversed rows make the training mean exactly zero.
    a = z[train]
    if a.shape[0] < a.shape[1]:
        eig, u = np.linalg.eigh(a @ a.T)
        assert eig[-152] > 1.0e-10
        v = (a.T @ u[:, -152:]) / np.sqrt(eig[-152:])
    else:
        eig, v = np.linalg.eigh(a.T @ a)
        assert eig[-152] > 1.0e-10
        v = v[:, -152:]
    scores = z @ v[:, ::-1]
    scores /= np.maximum(np.sqrt(np.mean(scores[train] ** 2, 0)), 1e-8)
    return z, scores


def readout(z, target, tr, te):
    a = z[tr]
    t = target / np.maximum(np.sqrt(np.mean(target[tr] ** 2, 0)), 1.0e-8)
    if a.shape[1] > len(a):
        pred = (z[te] @ a.T) @ np.linalg.solve(a @ a.T + 100 * np.eye(len(a)), t[tr])
    else:
        pred = z[te] @ np.linalg.solve(a.T @ a + 100 * np.eye(a.shape[1]), a.T @ t[tr])
    return np.column_stack((np.sum(t[te] ** 2, 1), np.sum((t[te] - pred) ** 2, 1)))


def train_score(x, y, tr, te, lam, neural, name, check, repairs):
    check()
    design = np.vstack((x[tr], -x[tr]))
    truth = np.r_[y[tr], 1 - y[tr]]
    if neural:
        a = predict(design, truth, np.vstack((x[te], -x[te])), lam, name, check)
        f, b = np.split(a, 2)
        return (f - b) / 2
    h = np.column_stack((np.ones(len(design)), design))
    penalty = np.diag(np.r_[0.0, np.full(x.shape[1], lam)])
    try:
        coef = binary(h, truth, penalty, check)
    except ArithmeticError as err:
        if str(err) != "Unconverged train likelihood":
            raise
        coef, steps, grad = newton(h, truth, penalty, check)
        repairs.append([name, lam, steps, grad])
    # Reverse logit subtraction cancels the fitted intercept.
    return x[te] @ coef[1:]


def held(inner, outer, y, tr, va, te, neural, name, check, repairs):
    costs = []
    grid = REGS if neural else GRID
    for lam in grid:
        z = train_score(
            inner, y, tr, va, lam, neural, name + ":validation", check, repairs
        )
        costs.append(-loglik(y[va], z).mean())
    assert np.isfinite(costs).all()
    selected = grid[np.argmin(costs)]
    return train_score(
        outer, y, ~te, te, selected, neural, name + ":refit", check, repairs
    ), selected
