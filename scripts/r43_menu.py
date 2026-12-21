"""TP240. CPU calibration of an action-conditioned latent predictor on made menus.

SIGReg follows LeJEPA v3, arXiv:2511.08544, section 4.3, averaged over
random directions. Prediction uses the chosen action. A dismissal has its
own binary coordinate. A single head scores each of six candidate predictions.
"""

import copy
import time

import numpy as np
import torch
import word_table_lane as lane
from r43_lock import seed
from torch import nn
from torch.nn import functional as F


def sigreg(x, directions=32):
    a = F.normalize(torch.randn(x.size(1), directions), dim=0)
    t = torch.linspace(-5, 5, 17)
    w = torch.exp(-t.square() / 2)
    v = (x @ a).unsqueeze(-1) * t
    err = (v.cos().mean(0) - w).square() + v.sin().mean(0).square()
    return len(x) * torch.trapezoid(err * w, t, dim=-1).mean()


def fixture():
    torch.manual_seed(seed("menu:fixture"))
    a = torch.randn(2048, 16)
    line = a[:, 0:1].expand_as(a)
    u = float(sigreg(a, 256))
    v = float(sigreg(line, 256))
    assert 0 < u < v / 5
    return [u, v]


class Net(nn.Module):
    def __init__(self, d=384, h=16):
        super().__init__()
        self.enc = nn.Linear(d, h)
        self.act = nn.Linear(d + 1, h)
        self.pred = nn.Sequential(nn.Linear(2 * h, 32), nn.SiLU(), nn.Linear(32, h))
        self.head = nn.Linear(h, 1)

    def all_scores(self, x, a):
        z = self.enc(x)
        e = self.act(a)
        h = self.pred(torch.cat((z[:, None].expand_as(e), e), -1))
        return self.head(h).squeeze(-1)


def train(net, data, ix, mode, check, weight=0.05):
    x, a, next_x, y, anchor = data
    opt = torch.optim.AdamW([p for p in net.parameters() if p.requires_grad], lr=0.003)
    for epoch in range(6):
        check()
        for ii in torch.as_tensor(ix, dtype=torch.long)[torch.randperm(len(ix))].split(
            256
        ):
            opt.zero_grad()
            if mode in ("linear", "supervised", "joint"):
                loss = F.cross_entropy(net.all_scores(x[ii], a[ii]), y[ii])
            else:
                loss = 0
            if mode in ("predict", "joint", "anchor"):
                z = net.enc(x[ii])
                q = net.enc(next_x[ii])
                h = net.act(a[ii, y[ii]])
                pred = net.pred(torch.cat((z, h), 1))
                loss = loss + (1 - weight) * F.mse_loss(pred, q)
                if weight:
                    loss = loss + weight * sigreg(torch.cat((z, q)))
                if mode == "anchor":
                    loss = loss + 0.1 * F.mse_loss(z[:, : anchor.shape[1]], anchor[ii])
            loss.backward()
            opt.step()
    return net


def made(g, n, cell):
    # A common noisy nonlinear observation map for the current and next states.
    h = g.normal(size=(n, 4)).astype("f")
    a = g.normal(size=(n, 6, 4)).astype("f")
    a[:, 0] = 0

    def project(v, M):
        return np.tanh(v @ M) + 0.12 * g.standard_normal(
            (*v.shape[:-1], 384), dtype="f"
        )

    map1 = g.normal(0, 0.42, (4, 384)).astype("f")
    states = 0.78 * h[:, None] + 0.65 * a
    cost = np.square(states - np.array([0.8, -0.25, 0.4, 0.15])).sum(-1)
    y = np.argmax(g.gumbel(size=cost.shape) - max(cell, 0) * cost, axis=1)
    nxt = (
        g.normal(size=h.shape).astype("f")
        if cell < 0
        else states[np.arange(n), y] + 0.13 * g.standard_normal(h.shape, dtype="f")
    )
    acts = np.zeros((n, 6, 385), dtype="f")
    acts[:, 0, -1] = 1
    acts[:, 1:, :384] = project(a[:, 1:], g.normal(0, 0.42, (4, 384)).astype("f"))
    return (
        torch.from_numpy(project(h, map1)),
        torch.from_numpy(acts),
        torch.from_numpy(project(nxt, map1)),
        torch.from_numpy(y),
        torch.from_numpy(h + 0.35 * g.standard_normal(h.shape, dtype="f")),
    ), h


def frozen(net, data, tr, check):
    model = copy.deepcopy(net)
    for p in model.parameters():
        p.requires_grad_(False)
    model.head.requires_grad_(True)
    return train(model, data, tr, "linear", check)


def losses(net, data, te):
    x, a, _, y, _ = data
    with torch.no_grad():
        return F.cross_entropy(
            net.all_scores(x[te], a[te]), y[te], reduction="none"
        ).numpy()


def erank(net, x):
    v = torch.linalg.svdvals(net.enc(x).detach().double())
    s = v / v.sum()
    return float(torch.exp(-torch.special.xlogy(s, s).sum()))


def one(uid, bucket, task, label, cell, check):
    g = np.random.default_rng(seed(label))
    torch.manual_seed(seed(label))
    data, h = made(g, len(uid), cell)
    test_w = g.permutation(5)[:2]
    test_t = g.permutation(5)[:2]
    a = np.isin(bucket, test_w)
    b = np.isin(task, test_t)
    tr = np.where(~a & ~b)[0]
    te = np.where(a & b)[0]
    assert len(tr) > 0 and len(te) > 0 and not set(uid[tr]) & set(uid[te])
    start = Net()
    prior = np.bincount(data[3][tr].numpy(), minlength=6) + 1
    base = -np.log(prior / prior.sum())[data[3][te].numpy()]
    r1 = train(copy.deepcopy(start), data, tr, "supervised", check)
    l1 = train(copy.deepcopy(start), data, tr, "predict", check)
    l2 = train(copy.deepcopy(start), data, tr, "predict", check, weight=0)
    fixed = frozen(l1, data, tr, check)
    joint = train(copy.deepcopy(l1), data, tr, "joint", check)
    z = l1.enc(data[0]).detach().double().numpy()
    z = np.c_[z, np.ones(len(z))]
    f = z[te] @ np.linalg.lstsq(z[tr], h[tr], rcond=None)[0]
    r2 = 1 - ((f - h[te]) ** 2).sum() / ((h[te] - h[te].mean(0)) ** 2).sum()
    _, ix = np.unique(uid[te], return_inverse=True)
    m = ix.max() + 1
    gain = np.stack(
        [base - losses(net, data, te) for net in [r1, fixed, joint]], axis=1
    )
    writer = np.array([gain[ix == i].mean(0) for i in range(m)])
    ci = np.quantile(writer[g.integers(m, size=(2000, m))].mean(1), 0.025, axis=0)
    assert np.isfinite(gain).all() and np.isfinite(r2)
    out = {
        "gain": writer.mean(0).tolist(),
        "passes": ((writer.mean(0) >= 0.005) & (ci > 0)).tolist(),
        "r2": float(r2),
        "writers": int(m),
        "ranks": [erank(net, data[0][te]) for net in [l1, l2]],
    }
    if cell == 2:

        def extra(idx, plain):
            anchored = train(copy.deepcopy(start), data, idx, "anchor", check)
            diff = losses(plain, data, te) - losses(
                frozen(anchored, data, idx, check), data, te
            )
            return float(np.mean([diff[ix == i].mean() for i in range(m)]))

        small = g.permutation(tr)[: len(tr) // 4]
        quarter = frozen(
            train(copy.deepcopy(start), data, small, "predict", check),
            data,
            small,
            check,
        )
        out["seedGain"] = [extra(small, quarter), extra(tr, fixed)]
    return out


def calibration(w, root, check, menus, deep=False):
    from w39_dec18b_selector import key

    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    test = fixture()
    bind, rows, _, pairs = menus(w, check)
    assert bind == lane.read(root / "dec21a-w02/TP240-bind.json")["result"]
    selected = [rows[i] for i, j in pairs]
    uid = np.unique([r["user"] for r in selected], return_inverse=True)[1]
    a = np.array([key("dec19c/author/" + r["user"]) % 5 for r in selected])
    b = np.array([key("G72:" + r["task"]) % 5 for r in selected])
    unit = "TP240-cal" + ("-deep" if deep else "")
    dest = root / unit
    dest.mkdir(exist_ok=True)
    groups = []
    n = 100 if deep else 20
    signature = lane.pin(__file__)
    for i, c in enumerate([-1, 0, 0.125, 0.5, 2]):
        samples = []
        for j in range(n):
            check()
            p = dest / f"{i}-{j}.json"
            lab = f"{unit}:{i}:{j}"
            if not p.exists():
                t = time.monotonic()
                data = one(uid, a, b, lab, c, check)
                lane.write(
                    p,
                    {
                        "label": lab,
                        "source": signature,
                        "seconds": time.monotonic() - t,
                        "data": data,
                    },
                )
            v = lane.read(p)
            assert v["label"] == lab and v["source"] == signature
            samples.append(v["data"])
            lane.write(
                dest / "progress.json",
                {
                    "verified": i * n + j + 1,
                    "total": n * 5,
                    "at": lane.now(),
                    "seconds": v["seconds"],
                    "fixture": test,
                },
            )
        groups.append(
            {
                "sharpness": c,
                "sets": n,
                "passes": np.sum([x["passes"] for x in samples], 0).tolist(),
                "gains": np.mean([x["gain"] for x in samples], 0).tolist(),
                "recovered": sum(x["r2"] >= 0.5 for x in samples),
                "rankLower": sum(x["ranks"][0] > x["ranks"][1] for x in samples),
                "ranks": np.mean([x["ranks"] for x in samples], 0).tolist(),
            }
        )
    sg = np.mean([x["seedGain"] for x in samples], 0)
    false = sum(sum(r["passes"]) for r in groups[:2])
    rising = bool(np.all(np.diff([r["gains"][1] for r in groups[1:]]) > 0))
    passed = (
        false <= 0.3 * n
        and min(r["recovered"] for r in groups[1:]) >= 0.8 * n
        and rising
        and groups[-1]["rankLower"] >= 0.8 * n
    )
    return {
        "fixture": test,
        "groups": groups,
        "passed": bool(passed),
        "false": false,
        "rising": rising,
        "seedGain": sg.tolist(),
        "seedPass": bool(sg[0] > sg[1]),
        "s_min": next(
            (r["sharpness"] for r in groups[2:] if r["passes"][1] >= 0.8 * n), None
        ),
    }
