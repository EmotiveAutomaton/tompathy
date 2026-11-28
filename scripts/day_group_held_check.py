"""Independent TP87 author bootstrap using empirical midranks for each unique value."""

import hashlib
import itertools

import numpy as np
from scipy.linalg import eigh
from tompathy_engine.packs.trigger import TAG_MAP_V2, TAGS


def control(weights, family, index):
    key = hashlib.sha256(f"TP87:{family}:{index}".encode("ascii")).digest()
    rng = np.random.default_rng(int.from_bytes(key[:8], byteorder="big"))
    if family == "rot":
        ortho, upper = np.linalg.qr(
            rng.standard_normal((weights.shape[1], weights.shape[1]))
        )
        return weights @ (ortho * np.sign(np.diag(upper)))
    if family == "iso":
        vectors = rng.standard_normal(weights.shape)
        return vectors / np.sqrt(np.einsum("ij,ij->i", vectors, vectors))[:, None]
    raise ValueError("Unknown TP87 control")


def pair_masks():
    thread = [
        ["status", "approval", "competition", "honor", "belonging", "power"],
        ["family", "contact", "romance"],
        ["curiosity", "indep"],
    ]
    groupings = [
        [
            [tag for tag in TAGS if TAG_MAP_V2.get(tag) == group]
            for group in sorted(set(TAG_MAP_V2.values()))
        ],
        thread,
        [*thread, ["order", "savings", "tranquility"]],
        [["order", "savings", "serenity"]],
    ]
    result = []
    for k, groups in enumerate(groupings):
        lookup = {name: j for j, g in enumerate(groups) for name in g}
        within, across = [], []
        for i, j in itertools.combinations(range(len(TAGS)), 2):
            a, b = lookup.get(TAGS[i]), lookup.get(TAGS[j])
            if a is not None and a == b:
                within.append((i, j))
            elif (a is not None and b is not None) or (
                k == 3 and (a is None) != (b is None)
            ):
                across.append((i, j))
        result.append((tuple(np.asarray(within).T), tuple(np.asarray(across).T)))
    return result


def independent(x, w, draws, check):
    cols = [np.unique(col, return_inverse=True)[1] for col in (x @ w.T).T]
    masks = pair_masks()
    matrices = []
    for i, weights in enumerate(draws):
        if i % 10 == 0:
            check()
        ranks = []
        for code in cols:
            totals = np.bincount(code, weights=weights)
            ranks.append((np.cumsum(totals) - totals * 0.5)[code])
        r = np.array(ranks)
        r -= ((r @ weights) / weights.sum())[:, None]
        r /= np.sqrt((r * r) @ weights)[:, None]
        matrix = (r * weights) @ r.T
        if i == 0:
            full = matrix
        eig, basis = eigh(matrix, driver="evd")
        rem = matrix - eig[-1] * np.outer(basis[:, -1], basis[:, -1])
        diagonal = np.sqrt(rem.diagonal())
        rem = rem / diagonal[:, None] / diagonal
        pair = []
        for m, values in ((matrix, eig), (rem, eigh(rem, eigvals_only=True))):
            pair.append(
                np.r_[values[::-1], [m[a].mean() - m[b].mean() for a, b in masks]]
            )
        matrices.append(pair)
    return np.array(matrices), full
