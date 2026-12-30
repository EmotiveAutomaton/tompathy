"""TP285. Read only frozen local matrices. Predict the next choice or client vote."""

import json
from collections import Counter, defaultdict

import numpy as np
import r45_sources as sources
import r46_natural as natural
import r46_targets as targets
import r47_prism as prism
import r47_room_inputs as rooms
import word_table_lane as lane
from r46_bind import key
from r46_features import batchwrite
from r46_text import components
from r48_lock import seed
from r48_reaction import exact, report
from scipy.optimize import minimize
from scipy.special import expit


def bank(old, previous, name, pairs, census):
    """Neither re-encode missing strings nor realign tables after seeing outcomes."""
    code, unit, folder = {
        "prism": ("b10", "TP275-panels", prism.PANEL),
        "annomi": ("b14", "TP276-rooms-b", rooms.PANEL),
    }[name]
    host = old / ("dec28a-" + code)
    path = host / "components" / (unit + ".json")
    assert lane.pin(path) == previous[code]
    receipt = lane.read(path)
    assert (
        receipt["owner"]
        == lane.read(host / "released.json")["owner"]
        == lane.read(host / "done.json")["owner"]
    )
    assert receipt["plan"] == lane.pin(host / "plan.json") and receipt["unit"] == unit
    meta = receipt["result"]
    assert all(meta["inputs"][k] == v for k, v in census.items())
    texts = sorted(dict.fromkeys(s for row in pairs for s in row), key=len)
    assert natural.signature(texts, natural.CURRENT) == meta["base"]["ordered"]
    folder = old / "glass" / folder
    assert lane.pin(folder / "inputs.npz") == meta["base"]["inputs"]
    assert lane.pin(folder / "readings.npz") == meta["readings"]
    lookup = {s: i for i, s in enumerate(texts)}
    with (
        np.load(folder / "inputs.npz", allow_pickle=False) as first,
        np.load(folder / "readings.npz", allow_pickle=False) as second,
    ):
        assert np.array_equal(
            first["indices"], [[lookup[p], lookup[a]] for p, a in pairs]
        )
        h = second["glass"].astype(float)
        assert h.shape == (len(texts), 38) and np.isfinite(h).all()
    return lookup, h, meta["readings"]


def assign(groups, label):
    ids = sorted(np.unique(groups), key=lambda t: seed(f"TP285-{label}-fold:{t}"))
    loc = {k: i % 5 for i, k in enumerate(ids)}
    return np.array([loc[k] for k in groups], dtype=int)


def plan_donors(counts, g, label):
    f = assign(g, label)
    donor = exact(np.asarray(counts), g, f, label)
    good = donor >= 0
    if len(np.unique(g[good])) < 11 or len(np.unique(f[good])) < 5:
        raise ValueError("insufficient supported held groups")
    return f, donor, good


def reduce_menu(logits, counts):
    start = np.cumsum(counts) - counts
    value = logits - np.repeat(np.maximum.reduceat(logits, start), counts)
    return value - np.repeat(np.log(np.add.reduceat(np.exp(value), start)), counts)


def estimate(features, outcome, fold, check, counts=None):
    """Fit a common penalty on exactly the same training menus or turns."""
    categorical = counts is not None
    logits = np.full((len(outcome), 3), np.nan)
    repeat = counts if categorical else 1
    for j in range(5):
        test = np.repeat(fold == j, repeat)
        sizes = counts[fold != j] if categorical else None
        y = outcome[~test]
        for k, arm in enumerate(features):
            check()
            avg = arm[~test].mean(0)
            scale = arm[~test].std(0).clip(1e-6)
            x = (arm - avg) / scale
            if not categorical:
                x = np.column_stack((np.ones(len(x)), x))
            z = x[~test]

            def objective(b, z=z, y=y, sizes=sizes):
                v = z @ b
                if sizes is not None:
                    lp = reduce_menu(v, sizes)
                    loss = -y @ lp
                    residual = np.exp(lp) - y
                else:
                    loss = (np.logaddexp(0, v) - y * v).sum()
                    residual = expit(v) - y
                penalized = b.copy()
                if sizes is None:
                    penalized[0] = 0
                return loss + 50 * (
                    penalized @ penalized
                ), z.T @ residual + 100 * penalized

            model = minimize(
                objective,
                np.zeros(z.shape[1]),
                jac=True,
                method="L-BFGS-B",
                options={"maxiter": 500, "ftol": 1e-11, "gtol": 1e-7},
                callback=lambda _: check(),
            )
            if not model.success:
                raise ArithmeticError("nonconverged group fit")
            logits[test, k] = x[test] @ model.x
    assert np.isfinite(logits).all()
    if categorical:
        assert np.allclose(np.add.reduceat(outcome, np.cumsum(counts) - counts), 1)
        loss = np.column_stack(
            [-reduce_menu(v, counts)[outcome.astype(bool)] for v in logits.T]
        )
    else:
        loss = np.logaddexp(0, logits) - logits * outcome[:, None]
    return logits, loss


def save(folder, label, groups, fold, length, donor, valid, logit, y, loss, **extra):
    """An alternate calculation validates the per-observation losses."""
    sizes = extra.get("sizes")
    if sizes is not None:
        logz = np.logaddexp.reduceat(logit, np.cumsum(sizes) - sizes, axis=0)
        alternate = logz - logit[y.astype(bool)]
    else:
        alternate = y[:, None] * np.logaddexp(0, -logit) + (
            1 - y[:, None]
        ) * np.logaddexp(0, logit)
    np.testing.assert_allclose(loss, alternate, rtol=0, atol=1e-10)
    path = folder / (label + ".npz")
    data = {
        "groups": groups,
        "fold": fold,
        "length": length,
        "donor": donor,
        "included": valid,
        "logits": logit,
        "target": y,
        "loss": loss,
        **extra,
    }
    if not path.exists():
        batchwrite(path, **data)
    with np.load(path, allow_pickle=False) as a:
        assert set(a.files) == set(data) and all(
            np.array_equal(a[k], v) for k, v in data.items()
        )
    return {
        **report(loss, groups[valid], label),
        "eligible": len(groups),
        "unmatched": int(sum(~valid)),
        "forecast": lane.pin(path),
    }


def selected(menu):
    if not menu or len({p for p, _, _ in menu}) != 1:
        return None
    marked = [j for j, (_, _, yes) in enumerate(menu) if yes]
    return marked[0] if len(marked) == 1 else None


def transition_menus(records):
    menus = defaultdict(list)
    skipped = Counter()
    for r in records:
        if type(r["score"]) not in (float, int):
            continue
        u, c, t, p, a = (
            r[k]
            for k in (
                "user_id",
                "conversation_id",
                "turn",
                "user_prompt",
                "model_response",
            )
        )
        if not (u and c and p and a and p.strip() and a.strip()):
            continue
        choice = r["if_chosen"]
        assert choice is None or choice in (True, False, 0, 1)
        menus[u, c, t].append((p, a, bool(choice)))
    links = []
    accepted = []
    for (u, c, t), menu in menus.items():
        before = menus.get((u, c, t - 1))
        if before is None:
            skipped["noPredecessor"] += 1
            continue
        i = selected(before)
        j = selected(menu)
        if i is None or j is None:
            skipped["ambiguous"] += 1
            continue
        if len(menu) < 2 or len({key(a) for _, a, _ in menu}) != len(menu):
            skipped["insufficientDistinct"] += 1
            continue
        p = menu[0][0]
        past, reply, _ = before[i]
        links.append(
            [
                ("user", u),
                ("conversation", c),
                ("prompt", key(past)),
                ("prompt", key(p)),
            ]
        )
        accepted.append((p, past, reply, [s for _, s, _ in menu], j))
    return accepted, components(links), dict(skipped)


def prism_panel(old, previous, folder, check):
    f = next(p for p in sources.checked("prism") if p.stem == "utterances")
    fields = (
        "user_id",
        "conversation_id",
        "turn",
        "score",
        "user_prompt",
        "model_response",
        "if_chosen",
    )
    with f.open("rb") as src:
        records = [{k: r[k] for k in fields} for r in map(json.loads, src)]
    pairs, census = prism.roster(records, check)
    lookup, h, pin = bank(old, previous, "prism", pairs, census)
    items, g, skipped = transition_menus(records)
    del records, pairs
    lengths = np.array([len(r.split()) for _, _, r, _, _ in items])
    f, donor, valid = plan_donors(lengths, g, "prism")
    sizes = np.array([len(a) for _, _, _, a, _ in items])[valid]
    y = np.concatenate(
        [
            np.eye(len(a))[j]
            for (_, _, _, a, j), use in zip(items, valid, strict=True)
            if use
        ]
    )
    rows = np.repeat(np.flatnonzero(valid), sizes)
    prompts = np.array([lookup[p] for p, _, _, _, _ in items])
    change = np.stack([h[lookup[r]] - h[lookup[p]] for _, p, r, _, _ in items])
    opt = h[[lookup[a] for i in np.flatnonzero(valid) for a in items[i][3]]]
    opt = opt - np.repeat(
        np.add.reduceat(opt, np.cumsum(sizes) - sizes, axis=0) / sizes[:, None],
        sizes,
        axis=0,
    )
    base = np.column_stack([opt, opt * h[prompts[rows]]])
    arms = [
        base,
        np.column_stack([base, opt * change[donor[rows]]]),
        np.column_stack([base, opt * change[rows]]),
    ]
    logits, loss = estimate(arms, y, f[valid], check, sizes)
    result = save(
        folder, "prism", g, f, lengths, donor, valid, logits, y, loss, sizes=sizes
    )
    return {
        **result,
        "skipped": skipped,
        "alternatives": len(y),
        "bank": pin,
        "menus": len(items) + sum(skipped.values()),
    }


def anno_panel(old, previous, folder, check):
    (path,) = sources.checked("annomi-full-transcripts")
    sessions = rooms.sessions(
        sources.project(
            path, ["transcript_id", "utterance_id", "interlocutor", "utterance_text"]
        ),
        check,
    )
    study = [(p, t) for p, t, _, _ in targets.cheng("S3", check)]
    pairs, meta = rooms.assemble(sessions, study)
    lookup, h, pin = bank(old, previous, "annomi", pairs, meta)
    seq = list(targets.annomi(check))
    assert len(seq) == 4651
    g = components([fields for *_, fields in seq])
    lengths = np.array([len(t.split()) for _, t, _, _ in seq])
    f, donor, valid = plan_donors(lengths, g, "annomi")
    p = h[[lookup[a] for a, *_ in seq]]
    t = h[[lookup[b] for _, b, _, _ in seq]]

    def interaction(treatment):
        shift = treatment - p[valid]
        return np.column_stack([p[valid], shift, p[valid] * shift])

    arms = [p[valid], interaction(t[donor[valid]]), interaction(t[valid])]
    y = (1 + np.array([v[0] for _, _, v, _ in seq])[valid]) / 2
    assert np.all((y >= 0) & (y <= 1))
    logits, loss = estimate(arms, y, f[valid], check)
    return {
        **save(folder, "annomi", g, f, lengths, donor, valid, logits, y, loss),
        "bank": pin,
    }


def run(root, plan, unit, check):
    assert unit == "TP285-reactions" and plan["step"] == "room-supplements"
    old = root.parents[1] / "r47/dec28a"
    previous = lane.read(old / "dec28a-b17/plan.json")
    assert lane.pin(old / "dec28a-b17/plan.json") == plan["handoff"]
    assert lane.read(root / "results/TP285-bind.json")["result"]["d4"] is False
    history = root / plan["historyBlock"] / "components/TP285-reactions.json"
    assert lane.pin(history) == plan["historyReceipt"]
    orig = lane.read(history)["result"]
    ext = lane.read(root / "results/TP285-ext-largest.json")
    assert ext["result"]["parentPin"] == plan["historyReceipt"]
    assert ext["result"]["forecastPin"] == orig["pin"]
    folder = root / "reactions"
    folder.mkdir(exist_ok=True)
    data = {"community": orig["panel"]}
    for k, op in (("annomi", anno_panel), ("prism", prism_panel)):
        check()
        dest = folder / (k + "-analysis.json")
        control = {
            "program": plan["scripts"]["r48_rooms.py"],
            "handoff": plan["handoff"],
            "source": plan["historyReceipt"],
        }
        if not dest.exists():
            lane.write(
                dest, {"control": control, "result": op(old, previous, folder, check)}
            )
        val = lane.read(dest)
        assert val["control"] == control and val["result"]["forecast"] == lane.pin(
            folder / (k + ".npz")
        )
        data[k] = val["result"]
    return {
        "panels": data,
        "d4": False,
        "openingPlacebo": "zero by construction",
        "historyReceipt": plan["historyReceipt"],
        "extReceipt": lane.pin(root / "results/TP285-ext-largest.json"),
        "host": "B",
    }
