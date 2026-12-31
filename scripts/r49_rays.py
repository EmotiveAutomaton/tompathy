"""TP287. Learn candidate rays without any test ticks, words or outcome labels.

Each fitter sees one matrix of training peaks in centered native coordinates.
The orientation and dictionary are frozen before projecting new observations.
"""

from dataclasses import dataclass

import numpy as np
from scipy.linalg import qr
from scipy.special import softmax

from r49_lock import seed

SIZES = (6, 8, 10, 12, 16)
METHODS = (
    "spa",
    "affine-spa",
    "xray",
    "sisal-split",
    "archetypes",
    "nmf-simplex",
    "farthest-sum",
    "maximin",
    "angular-maximin",
    "volume-greedy",
    "projection-pursuit",
    "dense-cover",
    "euclidean",
    "spherical",
    "trimmed",
    "medoid",
    "geometric-median",
    "fuzzy",
    "soft-kmeans",
    "von-mises",
    "diagonal-mixture",
    "opponent-fan",
    "ring-map",
    "ward",
)


def norm(x):
    return np.linalg.norm(x, axis=1, keepdims=True)


def unit(x):
    return x / np.maximum(norm(x), 1e-12)


def dist(x, y):
    return np.maximum(norm(x) ** 2 + norm(y).T ** 2 - 2 * x @ y.T, 0.0)


def simplex(x):
    """Rowwise Euclidean projection with no adjustable sparsity cut."""
    v = -np.sort(-x, axis=1)
    c = (np.cumsum(v, axis=1) - 1) / np.arange(1, v.shape[1] + 1)
    i = np.maximum((v > c).sum(1) - 1, 0)
    return np.maximum(x - c[np.arange(len(x)), i, None], 0.0)


def lift(x):
    return np.column_stack((np.maximum(x, 0), np.maximum(-x, 0)))


def unlift(x):
    a, b = np.hsplit(x, 2)
    return a - b


def spa(x, k, affine=False):
    m = np.column_stack((x, np.ones(len(x)))) if affine else x
    return x[qr(m.T, mode="economic", pivoting=True)[2][:k]].copy()


def xray(x, k):
    """Exterior-point residual search on a nonnegative lift, with projected NNLS."""
    a = lift(x)
    den = a.sum(1).clip(1e-12)
    residual = a.copy()
    chosen = []
    for _ in range(k):
        extreme = residual[norm(residual)[:, 0].argmax()]
        scores = a @ extreme / den
        scores[chosen] = -np.inf
        chosen.append(int(scores.argmax()))
        rays = a[chosen]
        gram = rays @ rays.T
        cross = a @ rays.T
        step = 1 / max(np.linalg.eigvalsh(gram)[-1], 1e-12)
        weights = np.zeros_like(cross)
        for _ in range(20):
            weights = np.maximum(weights + step * (cross - weights @ gram), 0.0)
        residual = a - weights @ rays
    return x[chosen].copy()


def minimum_volume(x, k):
    """SISAL objective, finite linearized split updates in homogeneous PCA space.

    Minimize -log|det Q| + lambda sum(max(0,-Z)), Z = QY.
    The column-sum constraint keeps the reconstructed barycentric weights affine.
    """
    mu = x.mean(0)
    _, _, vt = np.linalg.svd(x - mu, full_matrices=False)
    basis = vt[: k - 1]
    reduced = (x - mu) @ basis.T
    scale = max(float(reduced.std()), 1e-9)
    y = np.column_stack((reduced / scale, np.ones(len(x)))).T
    q = np.linalg.inv(spa(y.T, k).T)
    affine = np.eye(k)[-1]
    z = q @ y
    dual = np.zeros_like(z)
    # Linearize the log volume, add a trust penalty and split the soft inequality.
    gram = y @ y.T
    weight = 10.0 / len(x)
    for _ in range(18):
        inv = np.linalg.inv(q).T
        trust = max(2.0, np.linalg.norm(inv, 2) ** 2)
        lhs = trust * np.eye(k) + gram
        update = np.linalg.solve(lhs, (trust * q + inv + (z - dual) @ y.T).T).T
        update += (affine - update.sum(0))[None, :] / k
        if np.linalg.slogdet(update)[0] != np.linalg.slogdet(q)[0]:
            break
        q = update
        a = q @ y + dual
        z = np.maximum(a, 0) + np.minimum(a + weight, 0)
        dual = a - z
    if np.linalg.cond(q) > 1e9:
        raise np.linalg.LinAlgError("unstable affine simplex")
    corners = np.linalg.inv(q).T
    if not np.allclose(corners[:, -1], 1.0, atol=1e-6):
        raise np.linalg.LinAlgError("non-affine inverse")
    return (corners[:, :-1] * scale) @ basis + mu


def archetypes(x, k):
    """Alternating least-squares steps on both simplex-constrained coefficient matrices."""
    ids = qr(x.T, mode="economic", pivoting=True)[2][:k]
    b = np.zeros((k, len(x)))
    b[np.arange(k), ids] = 1.0
    a = softmax(-dist(x, x[ids]) / x.shape[1], axis=1)
    xx = np.linalg.norm(x, 2) ** 2
    for _ in range(15):
        centers = b @ x
        a = simplex(
            a
            - ((a @ centers - x) @ centers.T)
            / max(np.linalg.norm(centers, 2) ** 2, 1e-12)
        )
        b = simplex(
            b
            - ((a.T @ (a @ centers - x)) @ x.T)
            / max(np.linalg.norm(a, 2) ** 2 * xx, 1e-12)
        )
    return b @ x


def nmf(x, k):
    matrix = lift(x)
    w = lift(spa(x, k))
    mixing = softmax(-dist(matrix, w) / x.shape[1], axis=1)
    for _ in range(20):
        mixing = simplex(
            mixing
            - ((mixing @ w - matrix) @ w.T) / max(np.linalg.norm(w, 2) ** 2, 1e-12)
        )
        w = np.maximum(
            0.0,
            w
            - (mixing.T @ (mixing @ w - matrix))
            / max(np.linalg.norm(mixing, 2) ** 2, 1e-12),
        )
    return unlift(w)


def anchors(x, k, method, rng):
    m = unit(x) if method in ("angular-maximin", "volume-greedy") else x
    scores = norm(x)[:, 0].copy()
    nearest = np.full(len(x), np.inf)
    total = np.zeros(len(x))
    ids = []
    if method == "farthest-sum":
        # Start from a representative radius to keep one moderate anchor in the set.
        scores = -np.abs(scores - np.median(scores))
    if method == "dense-cover":
        density = np.exp(-dist(x, x) / x.shape[1]).mean(1)
        scores = density.copy()
    if method == "projection-pursuit":
        axes = unit(rng.normal(size=(4 * k, x.shape[1])))
        extremes = m @ axes.T
        scores = extremes[:, 0].copy()
    for j in range(k):
        scores[ids] = -np.inf
        i = int(scores.argmax())
        ids.append(i)
        radius = norm(m - m[i])[:, 0]
        nearest = np.minimum(nearest, radius)
        total += radius
        if method == "farthest-sum":
            scores = total.copy()
        elif method == "dense-cover":
            scores = density * nearest
        elif method == "volume-greedy":
            g = np.eye(m.shape[1]) + m[ids].T @ m[ids]
            scores = np.sum(m * np.linalg.solve(g, m.T).T, axis=1)
        elif method == "projection-pursuit":
            scores = extremes[:, j + 1].copy()
        else:
            scores = nearest.copy()
    return x[ids].copy()


def cycle(weights, directions):
    """Greedy undirected cycle on training co-activation with deterministic tie breaks."""
    similarities = weights.T @ weights
    similarities /= np.maximum(
        np.sqrt(np.outer(np.diag(similarities), np.diag(similarities))), 1e-12
    )
    similarities += 1e-7 * (directions @ directions.T)
    tour = [int(weights.sum(0).argmax())]
    unused = set(range(weights.shape[1])) - set(tour)
    while unused:
        _, j, front = max(
            (similarities[tour[pos], j], j, pos == 0) for j in unused for pos in (0, -1)
        )
        tour.insert(0 if front else len(tour), j)
        unused.remove(j)
    return np.array(tour)


def prototypes(x, k, method, rng):
    c = anchors(x, k, "angular-maximin", rng)
    u = unit(x)
    v = np.ones_like(c)
    prior = np.full(k, 1 / k)
    if method == "ring-map":
        order = cycle(softmax(x @ unit(c).T, axis=1), unit(c))
        c = c[order]
    for j in range(10):
        sq = dist(x, c)
        cos = u @ unit(c).T
        if method in (
            "euclidean",
            "spherical",
            "trimmed",
            "medoid",
            "geometric-median",
        ):
            ids = cos.argmax(1) if method == "spherical" else sq.argmin(1)
            for i in range(k):
                selected = x[ids == i]
                if not len(selected):
                    continue
                if method == "trimmed":
                    d = norm(selected - c[i])[:, 0]
                    selected = selected[d <= np.quantile(d, 0.8)]
                if method == "medoid":
                    c[i] = selected[np.sqrt(dist(selected, selected)).sum(1).argmin()]
                elif method == "geometric-median":
                    center = selected.mean(0)
                    for _ in range(4):
                        w = 1.0 / norm(selected - center).clip(0.001)
                        center = (w * selected).sum(0) / w.sum()
                    c[i] = center
                else:
                    c[i] = (unit(selected) if method == "spherical" else selected).mean(
                        0
                    )
            continue
        if method == "fuzzy":
            w = 1.0 / sq.clip(1e-9)
            w = (w / w.sum(1, keepdims=True)) ** 2
        elif method == "soft-kmeans":
            w = softmax(-sq / (2 + 0.3 * (9 - j)), axis=1)
        elif method == "von-mises":
            w = softmax(8 * cos, axis=1)
        elif method == "diagonal-mixture":
            likelihood = (
                x**2 @ (1.0 / v).T - 2 * x @ (c / v).T + (c**2 / v + np.log(v)).sum(1)
            )
            w = softmax(np.log(prior.clip(1e-9)) - 0.5 * likelihood, axis=1)
            prior = w.mean(0)
        elif method == "opponent-fan":
            # Inhibit each ray's strongest opposing activation before updating its prototype.
            z = unit(c)
            opposite = (z @ z.T).argmin(1)
            w = softmax(9 * (cos - 0.5 * np.maximum(0, cos[:, opposite])), axis=1)
        elif method == "ring-map":
            hit = cos.argmax(1)
            d = abs(hit[:, None] - np.arange(k))
            w = np.exp(-0.5 * (np.minimum(d, k - d) / (1.8 - 0.15 * j)) ** 2)
        else:
            raise ValueError("unknown assignment rule")
        denom = w.sum(0)[:, None].clip(1e-10)
        c = w.T @ (u if method == "von-mises" else x) / denom
        if method == "diagonal-mixture":
            v = np.maximum(w.T @ (x**2) / denom - c**2, 0.05)
    return c


def dictionary(x, k, method, rng):
    if method == "spa":
        return spa(x, k)
    if method == "affine-spa":
        return spa(x, k, True)
    if method == "xray":
        return xray(x, k)
    if method == "sisal-split":
        return minimum_volume(x, k)
    if method == "archetypes":
        return archetypes(x, k)
    if method == "nmf-simplex":
        return nmf(x, k)
    if method in METHODS[6:12]:
        return anchors(x, k, method, rng)
    if method == "ward":
        from scipy.cluster.hierarchy import linkage, cut_tree

        groups = cut_tree(linkage(x, method="ward"), n_clusters=k).ravel()
        return np.stack([x[groups == i].mean(0) for i in range(k)])
    return prototypes(x, k, method, rng)


@dataclass(frozen=True)
class Model:
    mean: np.ndarray
    scale: np.ndarray
    directions: np.ndarray
    estimator: str

    def logit(self, x):
        return ((x - self.mean) / self.scale) @ self.directions.T

    def encode(self, x):
        return softmax(self.logit(x), axis=1)


def select(train, voiced, bursts, inner, purpose, check):
    """Only training peaks and a separate unselected tuning set enter selection."""
    if (
        train.ndim != 2
        or train.shape[1] < max(SIZES)
        or inner.ndim != 2
        or inner.shape[1] != train.shape[1]
    ):
        raise ValueError("expected at least sixteen input coordinates")
    if (
        min(len(train), len(inner)) < 2 * max(SIZES)
        or not np.isfinite(train).all()
        or not np.isfinite(inner).all()
    ):
        raise ValueError("insufficient finite training or tuning data")
    mask = np.asarray(voiced, dtype=bool)
    if (
        mask.shape != (len(train),)
        or bursts.shape != mask.shape
        or not np.isfinite(bursts).all()
    ):
        raise ValueError("inconsistent voice or burst vector")
    if mask.sum() < 2 * max(SIZES):
        raise ValueError("not enough voiced peaks")
    mu = train.mean(0)
    scale = train.std(0)
    scale[scale < 1e-8] = 1.0
    z = (train - mu) / scale
    valid = unit((inner - mu) / scale)
    order = np.flatnonzero(mask)
    order = order[np.argsort(-bursts[order], kind="stable")]
    fit = z[order[: min(512, max(2 * max(SIZES), len(order) // 3))]]
    if np.linalg.matrix_rank(fit - fit.mean(0)) < max(SIZES) - 1:
        raise ValueError("rank-deficient fit")
    winner = None
    grid = []
    for k in SIZES:
        for method in METHODS:
            check()
            rng = np.random.default_rng(seed(f"{purpose}:{method}:{k}"))
            try:
                raw = dictionary(fit, k, method, rng)
            except np.linalg.LinAlgError:
                grid.append([method, k, None, "singular"])
                continue
            rays = unit(raw)
            if (
                rays.shape != (k, train.shape[1])
                or not np.isfinite(rays).all()
                or np.any(norm(rays) < 0.999)
                or np.linalg.matrix_rank(rays[:-1] - rays[-1]) != k - 1
            ):
                grid.append([method, k, None, "degenerate"])
                continue
            scores = valid @ rays.T
            first = scores.argmax(1)
            counts = np.bincount(first, minlength=k)
            if np.any(counts == 0):
                grid.append([method, k, None, "unrepresented"])
                continue
            best = np.partition(scores, k - 2, axis=1)[:, -2:]
            # Average held directional margin, normalized by runner-up distance.
            skill = float(
                np.mean((best[:, 1] - best[:, 0]) / np.maximum(1.0 - best[:, 0], 1e-10))
            )
            grid.append([method, k, skill, "fit"])
            if winner is None or skill > winner[0]:
                winner = (skill, method, rays)
    if winner is None:
        raise ValueError("no eligible directions")
    _, name, rays = winner
    order = cycle(softmax(fit @ rays.T, axis=1), rays)
    return Model(mu, scale, rays[order], name), grid
