"""TP181 audit of the original TP54 pooled within-stratum log odds."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from scipy.special import expit
from w39_event import RATINGS
from w39_week41_plain import event_plain_rows
from w39_week42_lead import margins
from w39_week42_parent_pairs import signed
from w39_week42_topup_audit_features import SOURCE_CAL
from w39_week42_topup_lag import operator

ORIGINAL = "d8011222d5cce1c7160f62dd815144a3ed177250da60bc8089676cee901e110d"


def logistic(x, y, weights):
    """Slope and inverse variance. Singular and separated strata receive no weight."""
    n, p = len(weights), x.shape[1]
    slopes, mass = np.zeros(n), np.zeros(n)
    b = np.zeros((n, p))
    outer = (x[:, :, None] * x[:, None, :]).reshape(len(y), p * p)
    active = np.flatnonzero(((weights @ y) > 0) & ((weights @ (1 - y)) > 0))
    for _ in range(60):
        if not len(active):
            break
        prob = expit(b[active] @ x.T)
        w = weights[active]
        h = (w * prob * (1 - prob) @ outer).reshape(-1, p, p)
        score = (w * (y - prob)) @ x
        ok = np.linalg.eigvalsh(h)[:, 0] > 1e-10
        inverse = np.linalg.inv(h[ok])
        active = active[ok]
        step = np.einsum("bij,bj->bi", inverse, score[ok])
        done = np.abs(step).sum(1) < 1e-8
        slopes[active[done]] = b[active[done], 1]
        mass[active[done]] = 1 / inverse[done, 1, 1]
        b[active] += step
        active = active[~done]
    return slopes, mass


def pool(groups, x, y, group, draws, check):
    totals = np.zeros((2, len(draws)))
    used = []
    for level in np.unique(groups):
        check()
        mask = groups == level
        for start in range(0, len(draws), 64):
            sl = slice(start, start + 64)
            b, w = logistic(x[mask], y[mask], draws[sl, :][:, group[mask]])
            if start == 0 and w[0]:
                used.append(str(level))
            totals[0, sl] += b * w
            totals[1, sl] += w
    if np.any(totals[1] <= 0):
        raise ValueError("Empty pooled draw")
    return totals[0] / totals[1], used


def measure(week, check):
    import pandas as pd
    from week_control import (
        GROUPS,
        TAGS,
        leaders,
        resamples,
        saved,
        standard,
        verify_order,
    )

    repo = week.parents[1]
    orig = repo / "engine/validation/readers-tp54-2026-11.json"
    require_pin(orig, ORIGINAL)
    prior = lane.read(orig)
    census = week / "cards/TP181-class/result.json"
    row = next(r for r in lane.read(census)["rows"] if r["study"] == "TP54")
    require_pin(repo / row["originalReport"], row["originalReportPin"])
    cal = repo / "docs/exchange/r42/block-06/results/TP160-events.json"
    require_pin(cal, SOURCE_CAL)
    m, mc, _ = margins(lane.read(cal)["aggregate"]["calibration"])
    archive = week / "copies/events.npz"
    require_pin(archive, lane.read(archive.with_suffix(".json"))["pin"])
    src = (
        week.parent / "readers/data/crowd-enVent2023/corpus/crowd-enVent_generation.tsv"
    )
    require_pin(src, prior["source"])
    raw = pd.read_csv(src, sep="\t", quoting=3, usecols=["text_id"], dtype=str).text_id
    tagroot = week.parent / "nine-channel/tp28-a"
    require_pin(tagroot / "receipt.json", prior["tagSource"])
    tag = saved(tagroot, "envent/scores.npz", lane.read(tagroot / "receipt.json"))
    verify_order(tag, raw)
    with np.load(tag, allow_pickle=False) as t:
        tags = standard(t["scores"].astype(float))
    resp = ["self_responsblt", "other_responsblt", "chance_responsblt"]
    with np.load(archive, allow_pickle=False) as d:
        if d["id"].tolist() != [lane.string_pin("R37:23:envent:" + key) for key in raw]:
            raise ValueError("TP54 order differs")
        plain, text = event_plain_rows(week, d["id"])
        use = np.isin(d["emotion"], ["anger", "sadness", "fear"])
        emo = d["emotion"][use]
        ids, g = np.unique(d["writer"][use], return_inverse=True)
        control = d["Y"][use, RATINGS.index("self_control")]
        r = d["Y"][use][:, [RATINGS.index(k) for k in resp]]
        plain, other = plain[use], signed(d["W"])[use]
    if len(emo) != prior["reports"] or len(ids) != prior["writers"]:
        raise ValueError("TP54 sample differs")
    levels = {
        k: tags[use][:, [TAGS.index(t) for t in ts]].mean(1)
        for k, ts in GROUPS.items()
        if k != "unplaced"
    }
    strata = {
        "responsibility": leaders(r, resp),
        "highestNeed": leaders(np.column_stack(list(levels.values())), list(levels)),
    }
    x = np.column_stack(
        [
            np.ones(len(emo)),
            (control - control.mean()) / control.std(),
            (plain - plain.mean(0)) / plain.std(0),
        ]
    )
    if not np.isfinite(np.column_stack([x, other, r])).all():
        raise ValueError("TP54 missing controls")
    draws = np.vstack([np.ones(len(ids)), resamples(len(ids))])
    op = operator(week)
    out, predictions = {}, {}
    for label in ["sadness", "fear"]:
        keep = np.isin(emo, ["anger", label])
        y = (emo[keep] == label).astype(float)
        for arm, groups in strata.items():
            args = (np.asarray(groups)[keep], x[keep])
            ref, _ = pool(args[0], args[1][:, :2], y, g[keep], draws[:1], check)
            target = prior[arm][label]["value"]
            val, used = pool(*args, y, g[keep], draws, check)
            lo, hi = np.quantile(val[1:], [0.025, 0.975])
            out.setdefault(arm, {})[label] = {
                "est": float(val[0]),
                "lo": float(lo),
                "hi": float(hi),
                "estimableStrata": used,
                "original": target,
                "replay": float(ref[0]),
            }
        pair = (
            pd.DataFrame({"B": plain[keep, 1], "W": other[keep]})
            .groupby(g[keep])
            .mean()
        )
        agreement = float(pair.corr().iloc[0, 1])
        if len(pair) < 100 or not 0 < agreement <= 1:
            raise ValueError("Insufficient agreement")
        fit = op.run(
            y,
            x[keep, 1:2],
            plain[keep],
            group=g[keep],
            n_folds=5,
            B=2000,
            n_shuffle=200,
            seed=0,
            rel_b=[1.0, agreement],
            score_names=[label],
        )
        predictions[label] = {
            "reports": len(y),
            "writers": len(pair),
            "agreement": agreement,
            "fit": fit,
            "descriptiveWord": op.word(fit, m, mc),
        }
    s = out["responsibility"]["sadness"]
    f = out["responsibility"]["fear"]
    fixed, updated = abs(s["original"]) / 2, abs(s["est"]) / 2
    return {
        "slopes": out,
        "predictions": predictions,
        "sourceMargins": [m, mc],
        "word": "kept" if s["hi"] < 0 else "gone" if s["lo"] >= 0 else "could not say",
        "originalHalfWidth": fixed,
        "adjustedHalfWidth": updated,
        "originalBandContainsFear": (-fixed < f["lo"] and f["hi"] < fixed),
        "adjustedBandContainsFear": (-updated < f["lo"] and f["hi"] < updated),
        "pins": {
            "parent": ORIGINAL,
            "calibration": SOURCE_CAL,
            "classification": lane.pin(census),
            "events": lane.pin(archive),
            "tags": lane.pin(tag),
            "text": lane.pin(text),
            "operator": lane.pin(Path(op.__file__)),
        },
    }
