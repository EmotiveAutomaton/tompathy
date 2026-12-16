"""Full-panel TP171 checks for event impact, third-wave concerns and topic residuals."""

from functools import partial

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_leg40_topics import source_panel
from w39_source import WAVES
from w39_week41_topics import writer_means
from w39_week42_cards import old_panels, qualified
from w39_week42_concerns import appraisals
from w39_week42_concerns import inputs as concern_inputs
from w39_week42_parent_pairs import inputs as impact_inputs
from w39_week42_parent_pairs import signed
from w39_week42_q83_pairs import paired_source
from w39_week42_second import paired_controls
from w39_week42_wave_residual import FIELD
from w39_week42_wave_residual import source as residual_source

UNIT = "TP171-waves-comparisons"
PINS = {
    "TP163-TP94h": "7ba05ce38dffc4246e2f5e565f5363304487cba81cef964fc985c5172591cfef",
    "TP163-TP94g": "b5976b7e0adfdf81da1b073b93ff6c751cd2556e9f4eccc1febed3aab4f8ef77",
    "TP163-TP119-waves": "2703a2a5601bdb3d9be97303e473d868706c5cb1f7d2da9763e691cea40d2a89",
}
LOCAL_CAL = "806ea8da8754a0d19c27658dc791951289069d473f7fe249e9e2ed9f90701df5"


def replaced(events, original, exchanged):
    """Names describe the combination. The first reader was B on events only."""
    if original.shape != exchanged.shape or len(events) != len(original):
        raise ValueError("Different reader shapes")
    return {"swap": exchanged, "mean": (original + exchanged) / 2}


def impact_pair(op, y, rating, plain, people, reliability, label):
    # TP163-cal stays on the workstation. Its original rule is applied there.
    out = op.run(y, rating, plain, group=people, rel_b=reliability, score_names=[label])
    return {
        "result": out,
        "localCalibrationPin": LOCAL_CAL,
        "writers": len(set(people)),
        "texts": len(y),
    }


def halves(week, check):
    from w39_week42_blocks import writer_halves
    from w39_week42_paired_extension import saved

    unit = "TP168-TP163-TP94h"
    key = "TP163-TP94h"
    path = week / "cards" / key / "result.json"
    require_pin(path, PINS[key])
    original = lane.read(path)
    op = qualified(week, "lead")
    y, scores, plain, people, _, _, _, _, pins = impact_inputs(week, key, check)
    if any(original["pins"][k] != v for k, v in pins.items()):
        raise ValueError("Historical event binding changed")
    x = scores["B-pleasantness"]
    take = np.isfinite(y) & np.isfinite(x)
    owners, ix = np.unique(people[take], return_inverse=True)
    if (len(owners), take.sum()) != (509, 603):
        raise ValueError("Changed impact sample")
    labels = writer_halves(owners.tolist())[ix]
    panels = {}
    for h in (0, 1):
        mask = take.copy()
        mask[take] = labels == h
        task = partial(
            impact_pair,
            op,
            y[mask],
            x[mask],
            plain[mask, :1],
            people[mask],
            [1.0],
            "B-pleasantness",
        )
        panels[str(h)] = saved(
            week / "cards" / unit, str(h), {key: PINS[key]}, task, check
        )
    return {
        "unit": unit,
        "parentPin": PINS[key],
        "panels": panels,
        "limit": "Each half is below 300 writers. Compare signs descriptively.",
    }


def run(week, check):
    from w39_week42_paired_extension import align, fit_pair, saved

    parents = {}
    for n, h in PINS.items():
        f = week / "cards" / n / "result.json"
        require_pin(f, h)
        parents[n] = lane.read(f)
    op = qualified(week, "lead")
    dest = week / "cards" / UNIT
    original, concerns, residual = parents.values()
    ratings, heads, baseline, writers, _, _, _, _, ip = impact_inputs(
        week, "TP163-TP94h", check
    )
    event_who, event_ids, eb, ew, ep = old_panels(week, "waves-events")
    if (
        not np.array_equal(event_who, writers)
        or not np.array_equal(signed(eb), baseline[:, 1])
        or any(original["pins"][k] != v for k, v in ip.items())
    ):
        raise ValueError("Original event comparison differs")
    _, ea, er = paired_controls(eb, ew, writers)
    event_values = replaced(event_ids, signed(eb), signed(ew))
    _, names, marks, targets, who, indices, records, _, cp = concern_inputs(week)
    plain, cc, _, extra = appraisals(week, records, check)
    cp.update(extra)
    if any(concerns["pins"][k] != v for k, v in cp.items()):
        raise ValueError("Original concern panel differs")
    narrative_ids, nw, nb, refs = paired_source(week, "G54")
    pos = {k: i for i, k in enumerate(narrative_ids)}
    idx = np.asarray([pos[row["id"]] for row in records])
    if len(set(idx)) != 1152 or not np.array_equal(
        signed(nw[idx]), plain[:, 1], equal_nan=True
    ):
        raise ValueError("Unmatched third-wave respondents")
    _, ca, cr = paired_controls(nw[idx], nb[idx], np.asarray(who))
    concern_values = replaced(idx, signed(nw[idx]), signed(nb[idx]))
    y, x, folds, columns, _, _, rp, _ = residual_source(week, check)
    if (
        residual["pins"] != rp
        or rp["eventReaders"] != ep
        or refs["G54"] != rp["readerW"]
    ):
        raise ValueError("Original residual or event reader binding differs")
    rows, _, groups, *_ = source_panel(week, WAVES, check)
    keys = narrative_ids + event_ids.tolist()
    roster = [r["id"] for r in rows]
    first = align(roster, keys, np.vstack((nw, eb)))
    second = align(roster, keys, np.vstack((nb, ew)))
    _, ra, rr = paired_controls(first, second, groups)

    def average(z):
        return writer_means(z[:, None], groups, np.isfinite(z))[:, 0]

    if not np.allclose(
        average(signed(first)), columns[:, 1], equal_nan=True, rtol=0, atol=1e-12
    ):
        raise ValueError("The original writer-level comparator changed")
    mixed_values = replaced(roster, signed(first), signed(second))
    pins = {**PINS, **refs}
    panels = {}
    for arm in ("swap", "mean"):
        panel = panels[arm] = {}
        role = "B" if arm == "swap" else "mean"
        for key, first_reading in heads.items():
            old = original["pairs"][key]
            val = event_values[arm]
            good = np.isfinite(first_reading) & np.isfinite(ratings)
            if key == "B-pleasantness":
                good = np.isfinite(val) & np.isfinite(ratings)
                func = partial(
                    impact_pair,
                    op,
                    ratings[good],
                    val[good],
                    baseline[good, :1],
                    writers[good],
                    [1.0],
                    "pleasantness",
                )
            else:
                data = np.column_stack((baseline[:, 0], val))
                func = partial(
                    impact_pair,
                    op,
                    ratings[good],
                    first_reading[good],
                    data[good],
                    writers[good],
                    [1.0, er["textPearson"][role]],
                    key,
                )
            if (
                int(good.sum()) != old["texts"]
                or len(set(writers[good])) != old["writers"]
            ):
                raise ValueError("Matched event sample changed")
            label = (
                "impact-pleasantness"
                if key == "B-pleasantness"
                else "impact-difference"
            )
            panel[label] = saved(dest, arm + "-" + label, pins, func, check)
        for label, (j, k) in zip(names, indices, strict=True):
            data = np.column_stack((plain[:, 0], concern_values[arm]))
            old = concerns["pairs"][label]
            func = partial(
                fit_pair,
                op,
                targets[:, k],
                marks[:, j],
                data,
                cr["textPearson"][role],
                old["forms"]["length"],
                cc,
                group=np.asarray(who),
                score_names=[label],
            )
            panel[label] = saved(dest, arm + "-" + label, pins, func, check)
            if old["role"] != "primary":
                panel[label] = {"result": panel[label]["result"], "descriptive": True}
        data = np.column_stack((columns[:, 0], average(mixed_values[arm])))
        rel = rr["writerPearson"][role]
        func = partial(
            op.run,
            y,
            x,
            data,
            folds=folds,
            rel_b=[1.0, rel] if rel else None,
            score_names=[FIELD],
        )
        panel["topic-residual"] = {
            "result": saved(dest, arm + "-residual", pins, func, check),
            "descriptive": True,
        }
    return {
        "unit": UNIT,
        "parents": pins,
        "panels": panels,
        "agreements": {"events": ea, "concerns": ca, "residual": ra},
        "limit": "Swap means W on events and B on narratives. The mean requires paired ratings. Acceptance and the topic residual are descriptive.",
    }
