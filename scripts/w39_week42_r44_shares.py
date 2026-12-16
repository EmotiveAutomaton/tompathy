"""TP190. Select mappings before estimating source-specific shares. No reader fitting."""
import csv
import time

import numpy as np
from scipy.special import ndtri
from scipy.stats import rankdata
import word_table_lane as lane


def traits(week, check):
    from w39_source import SUPPORT, verify_stage, MARKERS
    from w39_event import RATINGS

    root = verify_stage(SUPPORT, check) / "raw"
    sources = {}
    for name in ["Studies 1a, 1b, and 1c", "Studies 2a and 2b"]:
        path = root / (name + " - exclusions done, with alphas for this dataset.dat")
        with path.open(encoding="utf-8-sig") as stream:
            names = {k.strip().lower() for k in next(csv.reader(stream, delimiter="\t"))}
        allow = {"praise", "feedback", "task_feedback", "social_feedback", "feedback_source",
                 "task", "openness", "extraversion", "competence", "nscond", "write", "regfoc"}
        sources[name] = dict(fields=sorted(allow & names), table=lane.pin(path))
    return {"sources": sources, "supportMarker": MARKERS[SUPPORT], "events": {
        "traits": 5, "writers": 2379, "ownAppraisals": len(RATINGS),
        "relevantFields": sorted(set(RATINGS) & {"goal_support", "self_control", "other_control",
                                                    "competence", "praise", "feedback_source"})},
        "limit": "A condition or a free narrative does not by itself identify praise versus task feedback. Control and goal support do not measure competence after feedback. Field inventory only."}


def shares(x, y, writer, seed=0):
    """One row per writer. Every deletion uses exactly the original folds."""
    people = np.unique(writer)
    if len(people) != len(y) or x.shape != (len(y), 17) or not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("Invalid writer-level need means")
    folds = np.array_split(np.random.default_rng(seed).permutation(people), 5)
    err = np.zeros(18)
    for hold in folds:
        test = np.isin(writer, hold)
        train = ~test
        y0 = y[train].mean()
        std = x[train].std(0)
        z = (x - x[train].mean(0))/np.where(std == 0, 1., std)
        for j in range(18):
            a = z if not j else np.delete(z, j-1, axis=1)
            # Unit ridge on training-standardized predictors, intercept unpenalized.
            b = np.linalg.solve(a[train].T@a[train] + np.eye(a.shape[1]), a[train].T@(y[train]-y0))
            err[j] += np.sum((y[test]-y0-a[test]@b)**2)
    loss = np.maximum(0., err[1:] - err[0])
    if not loss.sum():
        raise ValueError("No positive held-out loss on deletion")
    return loss/loss.sum()


def rank_link(x, y):
    x, y = (rankdata(t, axis=-1) for t in (x, y))
    x, y = x-x.mean(-1, keepdims=True), y-y.mean(-1, keepdims=True)
    norm = np.linalg.norm(x, axis=-1)*np.linalg.norm(y, axis=-1)
    return np.sum(x*y, axis=-1) / np.where(norm > 0, norm, np.nan)


def association(share, lead, source, seed, draws=2000):
    rng = np.random.default_rng(seed)
    ix = np.empty((draws, len(source)), dtype=int)
    dealt = np.empty_like(ix)
    for key in np.unique(source):
        cols = np.flatnonzero(source == key)
        ix[:, cols] = rng.choice(cols, (draws, len(cols)))
        dealt[:, cols] = cols[np.argsort(rng.random((draws, len(cols))), 1)]
    perm = rank_link(share[dealt], lead)
    boot = rank_link(share[ix], lead[ix])
    point = rank_link(share, lead)
    if not np.isfinite(point) or not np.isfinite(perm).all() or not np.isfinite(boot).any():
        raise ValueError("Non-identifiable rank link")
    return dict(link=float(point), cutoff=float(np.quantile(perm, .95)),
                interval=np.nanquantile(boot, [.025, .975]).tolist(),
                undefined=int(np.isnan(boot).sum()), draws=draws)


def made_leads(shares_, widths, target, seed):
    """Spearman target via a Gaussian copula. Validate attained links separately."""
    if not np.isfinite(widths).all() or min(widths) <= 0:
        raise ValueError("Printed interval widths required")
    z = ndtri((rankdata(shares_) - .5)/len(shares_))
    r = 2*np.sin(np.pi*target/6)
    normal = np.random.default_rng(seed).normal(size=len(z))
    return (r*z + np.sqrt(1-r*r)*normal) * widths / 3.92


def build(week, check):
    start = time.monotonic()
    bind = week / "cards/TP190-bind/result.json"
    d = lane.read(bind)
    usable = [r for r in d["mapping"] if r["need"] and r["listedInPrimary"]]
    source = np.array([r["source"] for r in usable])
    rng = np.random.default_rng(190)
    x = rng.normal(size=(300, 17))
    fitted = shares(x, x[:, 2], np.arange(len(x)))
    if fitted[2] < .99 or not np.isclose(fitted.sum(), 1):
        raise ValueError("Deletion check failed")
    check()
    # Exercise the code on fabricated shares respecting the bound source/tag ties.
    # Never use these unit widths as the study calibration.
    values = {key: rng.random() for key in sorted({(r["source"], r["need"]) for r in usable})}
    test = np.array([values[r["source"], r["need"]] for r in usable])
    result = dict(bind=lane.pin(bind), eligible=len(usable), distinct=len(values),
                  syntheticDeletion=float(fitted[2]), targets=[0., .2, .4, .6])
    if len(test) >= 12:
        trial = association(test, test, source, 0)
        if not np.isclose(trial["link"], 1):
            raise ValueError("Rank link fixture failed")
        for target in result["targets"]:
            check()
            if not np.isfinite(made_leads(test, np.ones(len(test)), target, 0)).all():
                raise ValueError("Synthetic lead fixture failed")
        result["identityLink"] = trial["link"]
    result["limit"] = "Fixture only. Before calibration reconcile score routes, printed interval widths and repeated outcomes within each source. No lead tested."
    return dict(result, seconds=time.monotonic()-start)


# The packet names no numerical margin. Use the smallest registered positive plant,
# in addition to the strict within-source shuffle test, before reading real leads.
MARGIN = .2
SOURCES = ("coso", "support", "waves")


def matched_means(writers, tags, ratings):
    """Use only texts with B's two ratings, in exactly the same order as the frozen tags."""
    from tompathy_engine.packs.trigger import FEATURES, TAGS, TAG_MAP_V2

    keep = [i for i, key in enumerate(TAGS) if key in TAG_MAP_V2]
    if tags.shape != (len(writers), len(TAGS)) or len(keep) != 17 or len(writers) != len(ratings):
        raise ValueError("Unaligned tag and rating rosters")
    a, b = [FEATURES.index(k) for k in ("pleasantness", "unpleasantness")]
    values = np.array([np.nan if r is None or r[a] is None or r[b] is None else r[a]-r[b]
                       for r in ratings], dtype=float)
    ok = np.isfinite(values)
    keys, index = np.unique(np.asarray(writers)[ok], return_inverse=True)
    n = np.bincount(index)
    x = np.column_stack([np.bincount(index, tags[ok, j])/n for j in keep])
    y = np.bincount(index, values[ok])/n
    return x, y, keys, [TAGS[i] for i in keep], int(ok.sum())


def source_shares(week, source, check):
    from w39_source import COSO, SUPPORT, WAVES
    from w39_waves import frozen
    from w39_week42_second import second_answers
    from w39_worry_followup import load_answers

    slug = dict(coso=COSO, support=SUPPORT, waves=WAVES)[source]
    rows, batch = frozen(week, slug, ("tags",), check)
    keep = np.array([(r["kind"] != "cookie" if source == "coso" else
                      r["kind"] == "event" if source == "waves" else True) for r in rows])
    selected = [r for r, flag in zip(rows, keep, strict=True) if flag]
    if source == "coso":
        b, receipt = second_answers(week, source, [r["id"] for r in selected])
    else:
        folder = week/"jobs/Q41"/slug
        b = load_answers(folder, selected, "B-features")
        receipt = lane.pin(folder/"done.json")
    x, y, writers, names, count = matched_means(
        [r["writer"] for r in selected], batch["tags"][keep], b)
    weights = shares(x, y, writers)
    return dict(eligible=len(selected), used=count, writers=len(writers),
                shares=dict(zip(names, weights.tolist(), strict=True)),
                marks=receipt, tags=lane.pin(week/"jobs/Q37"/slug/"done.json"))


def simulate(values, widths, sources, check):
    cells = []
    for i, target in enumerate((0., .2, .4, .6)):
        points = []
        hits = 0
        for rep in range(20):
            check()
            generated = made_leads(values, widths, target, [0, i, rep, 0])
            score = association(values, generated, sources, [0, i, rep, 1])
            points.append(score["link"])
            hits += int(score["link"] > score["cutoff"] and score["link"] >= MARGIN)
        cells.append(dict(target=target, hits=hits, panels=len(points),
                          achieved=np.quantile(points, [.05, .5, .95]).tolist()))
    return cells


def sensitivity(cells):
    if [r["target"] for r in cells] != [0., .2, .4, .6] or any(
            r["panels"] != 20 or not 0 <= r["hits"] <= 20 for r in cells):
        raise ValueError("Incomplete TP190 calibration")
    return (next((r["target"] for r in cells[1:] if r["hits"] >= 16), None)
            if cells[0]["hits"] < 2 else None)


def measure(week, name, check):
    from rapid_gpu import require_pin

    parent = week/"cards/TP190-bind/result.json"
    built = lane.read(week/"cards/TP190-build/result.json")
    require_pin(parent, built["bind"])
    binding = lane.read(parent)
    if binding["single"] != 43 or built["eligible"] != 12:
        raise ValueError("Different SINGLE assignments")
    readings = {}
    for source in SOURCES:
        path = week/"cards"/("TP160-"+source)/"result.json"
        require_pin(path, binding["sources"][source]["receipt"])
        record = lane.read(path)
        readings[source] = record["panels"][record["primary"]]["results"]["registered"]["scores"]
    if name == "TP190-share":
        path = week/"cards/TP190-cal/result.json"
        cal = lane.read(path)
        if (cal["build"] != lane.pin(week/"cards/TP190-build/result.json")
                or not cal["qualified"] or sensitivity(cal["cells"]) != cal["smallest"]):
            raise ValueError("No calibrated comparison")
        leads = []
        for row in cal["outcomes"]:
            z = readings[row["source"]][row["outcome"]]
            leads.append(z["skill_b"] - z["skill_a"])
        score = association(np.array([r["share"] for r in cal["outcomes"]]),
                            np.asarray(leads), np.array([r["source"] for r in cal["outcomes"]]), 0)
        result = "could not say"
        if score["link"] > score["cutoff"] and score["link"] >= MARGIN:
            result = "met"
        elif score["link"] <= score["cutoff"] and score["interval"][1] < cal["smallest"]:
            result = "loses"
        return dict(score=score, verdict=result, leads=leads, calibration=lane.pin(path))
    if name != "TP190-cal":
        raise ValueError(name)
    roster = {src: source_shares(week, src, check) for src in SOURCES}
    outcomes = []
    for row in binding["mapping"]:
        if not row["need"] or not row["listedInPrimary"]:
            continue
        src, item, tag = row["source"], row["outcome"], row["need"]
        z = readings[src][item]
        width = z["lead"]["hi"] - z["lead"]["lo"]
        if np.isfinite(width) and width > 0:
            outcomes.append(dict(source=src, outcome=item, need=tag, width=width,
                                 share=roster[src]["shares"][tag], observations=z["n"]))
    if len({(r["source"], r["outcome"]) for r in outcomes}) != len(outcomes):
        raise ValueError("Repeated instrument outcome")
    values = np.array([r["share"] for r in outcomes])
    widths = np.array([r["width"] for r in outcomes])
    sources = np.array([r["source"] for r in outcomes])
    tests = simulate(values, widths, sources, check) if len(outcomes) >= 12 else []
    first = sensitivity(tests) if tests else None
    return dict(roster=roster, outcomes=outcomes, single=binding["single"], margin=MARGIN,
                build=lane.pin(week/"cards/TP190-build/result.json"), cells=tests,
                qualified=first is not None, smallest=first,
                limit="One primary width per mapped question. Alternative TP163 and TP171 "
                      "forecasts do not multiply observations. The simulated links are targets, "
                      "not guaranteed sample correlations. No association of real leads tested.")
