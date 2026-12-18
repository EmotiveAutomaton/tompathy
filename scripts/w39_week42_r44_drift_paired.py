"""TP193-drift-paired. Resample the same writers across all columns and both splits."""
import numpy as np


def paired_gaps(matrix, weights):
    x = np.asarray(matrix, dtype=float)
    if x.ndim != 3 or x.shape[1] != 4 or not np.isfinite(x).all():
        raise ValueError("Require four complete split links per writer and tag")
    w = np.asarray(weights, float)
    w = w / w.sum(axis=1, keepdims=True)

    def corr(a, b):
        ma, mb = w @ a, w @ b
        denom = np.sqrt(np.maximum(0, w @ (a*a)-ma*ma)*np.maximum(0, w @ (b*b)-mb*mb))
        return np.divide(w @ (a*b)-ma*mb, denom, out=np.full_like(ma, np.nan), where=denom>1e-12)

    return corr(x[:, 0], x[:, 1])-corr(x[:, 2], x[:, 3])


def paired_summary(rows, parent, labels, check):
    if len(rows) != 852 or len(labels) != 19:
        raise ValueError("Parent coverage changed")
    x = np.asarray(rows)
    n = len(rows)
    point = np.array([parent[k]["gap"] for k in labels])
    error = float(np.max(np.abs(paired_gaps(x,np.ones((1,n)))[0]-point)))
    if not np.isfinite(error) or error > 1e-10:
        raise ValueError("Parent point estimates do not match")
    rng = np.random.default_rng(0)
    draws = []
    for _ in range(20):
        check()
        draws.append(paired_gaps(x, rng.multinomial(n,np.full(n,1/n),size=100)))
    draws = np.vstack(draws)
    draws = draws[np.isfinite(draws).all(1)]
    if len(draws) < 1900:
        raise ValueError("Too many undefined resamples")
    width = float(np.quantile(np.abs(draws-point).max(axis=1),.95))
    limits = np.quantile(draws,[.025,.975],axis=0).T
    counts = np.bincount((draws<0).sum(axis=1),minlength=20)
    return dict(median=float(np.median(point)), interval=np.quantile(np.median(draws,axis=1),[.025,.975]).tolist(),
                maxError=error, valid=len(draws), undefined=2000-len(draws), width=width,
                counts=counts.tolist(), tags={k:[float(z),*ci.tolist(),float(z-width),float(z+width)]
                                            for k,z,ci in zip(labels,point,limits,strict=True)})
