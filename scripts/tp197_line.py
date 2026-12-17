"""One line with a place and a spread for each feeling: fit, deviance and made reports.
Analyst's module of 16 December 2026 for units TP197-line and TP197-cal-line. Made data and tables of counts only.
Model: a report of feeling f has a number x = place_f + spread_f * z, z standard normal.
Her code k has log odds a_k + s_k * x. Fixed: a = s = 0 for code 4, place 0 and spread 1 for anger.
Free values, in this order: a for codes 1, 2, 3, 5; s for codes 1, 2, 3, 5;
places for fear, sadness, disgust, shame, guilt; log spreads for the same five. 18 in all.
Tables are 6 by 5: rows fear, anger, sadness, disgust, shame, guilt; columns codes 1 to 5."""
import numpy as np
from scipy.optimize import minimize

FEEL = ["fear", "anger", "sadness", "disgust", "shame", "guilt"]
IK = [0, 1, 2, 4]          # codes 1, 2, 3, 5 (code 4 is the reference)
IF = [0, 2, 3, 4, 5]       # every feeling but anger
NG = 2001
Z = np.linspace(-8.0, 8.0, NG)
W = np.exp(-0.5 * Z * Z); W /= W.sum()
BOUNDS = (30.0, 10.0, 1.6)  # the default box: a and s; places; log spreads
WIDE = (60.0, 10.0, 2.3)    # the wide box

def unpack(t):
    a = np.zeros(5); s = np.zeros(5); m = np.zeros(6); ls = np.zeros(6)
    a[IK] = t[0:4]; s[IK] = t[4:8]; m[IF] = t[8:13]; ls[IF] = t[13:18]
    return a, s, m, ls

def pack(a, s, m, ls):
    return np.concatenate([np.asarray(a)[IK], np.asarray(s)[IK], np.asarray(m)[IF], np.asarray(ls)[IF]])

def _parts(t):
    a, s, m, ls = unpack(t)
    sig = np.exp(ls)
    x = m[:, None] + sig[:, None] * Z[None, :]
    eta = a[None, None, :] + s[None, None, :] * x[:, :, None]
    eta = eta - eta.max(axis=2, keepdims=True)
    p = np.exp(eta); p /= p.sum(axis=2, keepdims=True)
    P = np.einsum('g,fgk->fk', W, p)
    return P, p, x, sig, s

def probs(t):
    """The 6 by 5 table of shares that the line gives."""
    return _parts(t)[0]

def nll_grad(t, C):
    P, p, x, sig, s = _parts(t)
    P = np.clip(P, 1e-300, None)
    f = -(C * np.log(P)).sum()
    r = C / P
    q = np.einsum('fk,fgk->fg', r, p)
    Gm = -W[None, :, None] * p * (r[:, None, :] - q[:, :, None])
    ga = Gm.sum(axis=(0, 1))
    gs = np.einsum('fgk,fg->k', Gm, x)
    gx = np.einsum('fgk,k->fg', Gm, s)
    gm = gx.sum(axis=1)
    gls = (gx * (sig[:, None] * Z[None, :])).sum(axis=1)
    return f, np.concatenate([ga[IK], gs[IK], gm[IF], gls[IF]])

def deviance_parts(t, C):
    """Each feeling's part of the deviance."""
    C = np.asarray(C, float)
    E = C.sum(axis=1, keepdims=True) * probs(t)
    out = np.zeros(6)
    for f in range(6):
        ok = C[f] > 0
        out[f] = 2.0 * (C[f, ok] * np.log(C[f, ok] / E[f, ok])).sum()
    return out

def deviance(t, C):
    return float(deviance_parts(t, C).sum())

def _box(bounds):
    b_as, b_m, b_ls = bounds
    return [(-b_as, b_as)] * 8 + [(-b_m, b_m)] * 5 + [(-b_ls, b_ls)] * 5

def start_values(n, seed=0):
    """n starts. Draws from a normal of spread .7 held to plus or minus 2; every second start has its a and s times 8."""
    rng = np.random.default_rng([seed, 11])
    out = []
    for i in range(n):
        t = np.clip(rng.normal(0.0, 0.7, 18), -2.0, 2.0)
        if i % 2 == 1:
            t[0:8] *= 8.0
        out.append(t)
    return out

def _run(t0, C, box):
    lo = np.array([b[0] for b in box]); hi = np.array([b[1] for b in box])
    r = minimize(nll_grad, np.clip(t0, lo, hi), args=(C,), jac=True, method="L-BFGS-B", bounds=box,
                 options={"maxiter": 2000, "maxfun": 4000, "ftol": 1e-13, "gtol": 1e-7})
    return r.x, float(r.fun)

def fit_line(C, starts=6, seed=0, bounds=BOUNDS):
    """Best of the starts; the best is then steepened (a and s doubled) and refitted while that lowers the loss."""
    C = np.asarray(C, float)
    box = _box(bounds)
    runs = [_run(t0, C, box) for t0 in start_values(starts, seed)]
    vals = np.array([v for _, v in runs])
    t, v = runs[int(vals.argmin())]
    for _ in range(4):
        t2 = t.copy(); t2[0:8] *= 2.0
        t2, v2 = _run(t2, C, box)
        if v2 < v - 1e-6:
            t, v = t2, v2
        else:
            break
    lo = np.array([b[0] for b in box]); hi = np.array([b[1] for b in box])
    on_bound = int(((t - lo) < 0.01).sum() + ((hi - t) < 0.01).sum())
    return {"theta": t, "nll": v, "deviance": deviance(t, C), "on_bound": on_bound, "start_nll": vals}

def make_codes(theta, has, cell="PLAIN", d=None, seed=0):
    """One made set of reports: respondents by six feelings, each report's code as 0 to 4, minus 1 where she has none.
    has: respondents by six feelings, True where she has a report with a code.
    PLAIN as the model says. LEVEL: z = .5 * her own draw + root(.75) * the report's. STYLE: a standard normal
    for each respondent and code, added to her log odds in all her reports. HEAVY: z from t with 5 degrees of
    freedom, scaled to unit spread. SKEW: z from an exponential less 1. d: 6 by 5, added to the log odds (a typed part)."""
    cells = ["PLAIN", "LEVEL", "STYLE", "HEAVY", "SKEW"]
    rng = np.random.default_rng([seed, cells.index(cell)])
    has = np.asarray(has, bool)
    n = has.shape[0]
    a, s, m, ls = unpack(theta)
    sig = np.exp(ls)
    if cell == "LEVEL":
        z = 0.5 * rng.standard_normal((n, 1)) + np.sqrt(0.75) * rng.standard_normal((n, 6))
    elif cell == "HEAVY":
        z = rng.standard_t(5, (n, 6)) * np.sqrt(3.0 / 5.0)
    elif cell == "SKEW":
        z = rng.exponential(1.0, (n, 6)) - 1.0
    else:
        z = rng.standard_normal((n, 6))
    x = m[None, :] + sig[None, :] * z
    eta = a[None, None, :] + s[None, None, :] * x[:, :, None]
    if cell == "STYLE":
        eta = eta + rng.standard_normal((n, 1, 5))
    if d is not None:
        eta = eta + np.asarray(d, float)[None, :, :]
    k = (eta + rng.gumbel(size=eta.shape)).argmax(axis=2)
    return np.where(has, k, -1)

def make_counts(theta, has, cell="PLAIN", d=None, seed=0):
    """The 6 by 5 table of one made set."""
    k = make_codes(theta, has, cell, d, seed)
    C = np.zeros((6, 5))
    for f in range(6):
        C[f] = np.bincount(k[k[:, f] >= 0, f], minlength=5)
    return C
