"""TP171. Compare a second reader and the paired mean on whole, matched sources."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week41_topics import writer_means
from w39_week42_cards import agreement_stats, qualified
from w39_week42_forecasts import source_data
from w39_week42_lead import answer_panel, answer_segment, claim_word
from w39_week42_negotiation_grid import JOBS, PARENT_PINS
from w39_week42_parent_pairs import inputs, signed

Q82_ORDER = "885bca7dfdbe25b9d79165b91de11396d28f6162047f730aa7af0700d4582b1a"
Q82_PROTOCOL = "c94baee0274f05d185781e3023604a38fbd94fc36cbd989e5775b9b0d1a7b8c4"
Q82_START = {"stories": 0, "coso": 2779, "negotiation": 11611, "forum": 23530}
STRESS_PIN = "3580da4a4bd3151170d0a95ee434b904d5d47348060a960987c90fdf7a5d343e"


def second_answers(week, source, ids):
    """A checkpoint is sufficient only when it covers the *entire* source in W's order."""
    root = week / "week42/inputs/appraisals/Q82"
    start = Q82_START[source]
    count = JOBS[source][1]
    end = start + count
    if len(ids) != count or len(set(ids)) != count:
        raise ValueError("Unexpected first-reader source size")
    chunks = sorted(
        ((lane.read(p), p) for p in root.glob("*/manifest.json")),
        key=lambda pair: pair[0]["start"],
    )
    values, pins = [], {}
    for meta, path in chunks:
        low, high = meta["start"], meta["stop"]
        if low >= end or high <= start:
            continue
        if (
            meta["job"] != "Q82"
            or meta["sourceOrderPin"] != Q82_ORDER
            or meta["protocolPin"] != Q82_PROTOCOL
            or not 0 <= low < high <= 49812
            or max(start, low) != start + len(values)
        ):
            raise ValueError("Overlapping, incomplete or mixed Q82 source")
        answers = answer_segment(path, meta)
        keys = list(answers)[max(start - low, 0) : min(high, end) - low]
        if keys != ids[len(values) : len(values) + len(keys)]:
            raise ValueError("The two readers saw different texts or orders")
        values.extend(answers[key] for key in keys)
        pins[path.parent.name] = lane.pin(path)
    if len(values) != count:
        raise ValueError("Q82 has not completed this source")
    return np.asarray(values, dtype=float), pins


def paired_controls(first, second, groups):
    stats = agreement_stats(groups, first, second)
    a, b = signed(first), signed(second)
    scores = {"B": b, "mean": (a + b) / 2}
    precision = {}
    for scale in ("writerPearson", "textPearson"):
        r = stats[scale]
        good = stats["writers"] >= 100 and r is not None and 0 < r <= 1
        precision[scale] = {
            "B": r if good else None,
            "mean": 2 * r / (1 + r) if good else None,
        }
    return scores, stats, precision


def roster(week, source, check):
    if source == "stories":
        from w39_week41_story_traits import story_roster

        _, _, rows, owners, who, _, consistent = story_roster(week)
        return [r["id"] for r in rows], owners[who], consistent[who]
    if source == "coso":
        from w39_rosters import staged
        from w39_source import COSO

        rows = [row for row in staged(week, COSO) if row["kind"] != "cookie"]
        return [row["id"] for row in rows], np.array([row["writer"] for row in rows]), np.ones(len(rows), bool)
    from w39_week42_rosters import all_turns, forum

    if source == "negotiation":
        rows = all_turns(week)
        people = np.asarray([int(r["writer"]) for r in rows])
    elif source == "forum":
        rows = forum(week, check)
        people = np.asarray([r["writer"] for r in rows])
    else:
        raise ValueError("The additional CoSoWELL comparisons also need Q83")
    return [r["id"] for r in rows], people, np.ones(len(rows), dtype=bool)


def fit(week, unit, check):
    source = unit.removeprefix("TP171-").removesuffix("-forecasts")
    dest = week / "cards" / unit
    primary_path = week / "cards" / ("TP160-" + source) / "result.json"
    require_pin(primary_path, PARENT_PINS[source])
    original = lane.read(primary_path)
    op = qualified(week, "lead")
    ids, people, take = roster(week, source, check)
    job, count = JOBS[source]
    answers, old_pins = answer_panel(week, job, count)
    if list(answers) != ids or old_pins != original["pins"][job]:
        raise ValueError("The original appraisal pass changed")
    first = np.asarray(list(answers.values()), dtype=float)
    second, second_pins = second_answers(week, source, ids)
    scores, agreement, precision = paired_controls(first, second, people)
    extra_pins = {}
    if source == "coso":
        from w39_rosters import staged
        from w39_source import COSO
        from w39_week42_q83_pairs import paired_source

        extra_ids, first_extra, second_extra, extra_pins = paired_source(week, "G56")
        extra = [row for row in staged(week, COSO) if row["kind"] == "cookie"]
        if extra_ids != [row["id"] for row in extra] or set(ids).intersection(extra_ids):
            raise ValueError("CoSoWELL picture-description roster differs from G56")
        _, agreement, precision = paired_controls(
            np.vstack((first, first_extra)), np.vstack((second, second_extra)),
            np.concatenate((people, [row["writer"] for row in extra])),
        )
    y, folds, plain, names, panels, main, source_pins = source_data(week, source, check)
    if (
        main != original["primary"]
        or names != original["scoreNames"]
        or any(original["pins"][k] != val for k, val in source_pins.items())
    ):
        raise ValueError("Different primary source or outcome")
    pins = {
        "primary": PARENT_PINS[source],
        "Q82": second_pins,
        **extra_pins,
        "operator": lane.pin(Path(op.__file__)),
    }
    if source == "stories":
        pins["TP163-TP104a"] = STRESS_PIN
    _, groups = np.unique(people[take], return_inverse=True)

    def average(values):
        selected = values[take]
        return writer_means(selected[:, None], groups, np.isfinite(selected))[:, 0]

    if not np.allclose(
        average(signed(first)), plain[:, 1], equal_nan=True, rtol=0, atol=1e-10
    ):
        raise ValueError("First-reader speaker ordering or scores changed")
    for forecast, previous in panels.values():
        for j, name in enumerate(names):
            ok = np.isfinite(y[:, j])
            if not np.isclose(
                op._spear(forecast[ok, j], y[ok, j]),
                previous[name]["original"],
                rtol=0,
                atol=1e-10,
            ):
                raise ValueError("Original held-out forecast failed to reproduce")

    def comparison(label, target, reading, controls, reliability, **kwargs):
        check()
        path = dest / (label + ".json")
        binding = {"unit": unit, "arm": label, "rel_b": reliability, "pins": pins}
        if not path.exists():
            result = op.run(
                target, reading, controls, rel_b=reliability, seed=0, **kwargs
            )
            lane.write(path, {"binding": binding, "result": result})
        saved = lane.read(path)
        if saved["binding"] != binding:
            raise ValueError("Stored comparison belongs to another arm")
        return saved["result"]

    def decision(fit_result, replay):
        calibration = original["calibration"]
        if fit_result["rel_b"] is None:
            calibration = {**calibration, "state": "correction unavailable"}
        return claim_word(op, fit_result, replay, calibration)

    results = {}
    for role, values in scores.items():
        rating = average(values)
        control = np.column_stack((plain[:, 0], rating))
        r = precision["writerPearson"][role]
        fits = {}
        for panel, (forecast, _) in panels.items():
            kwargs = {"folds": folds, "score_names": names, "reading_pred": forecast}
            label = role + "-" + panel
            base = comparison(
                label, y, None, control, [1.0, r] if r else None, **kwargs
            )
            expanded = np.column_stack(
                (control, control**2, control[:, 0] * control[:, 1])
            )
            curve = comparison(label + "-nonlinear", y, None, expanded, None, **kwargs)
            replay = original["panels"][panel]["results"]["length"]
            fits[panel] = {
                "registered": base,
                "nonlinear": curve,
                "rule": decision(base, replay),
            }
        results[role] = {
            "observedWriters": int(np.isfinite(rating).sum()),
            "panels": fits,
        }

    stress = {}
    if source == "stories":
        stress_path = week / "cards/TP163-TP104a/result.json"
        require_pin(stress_path, STRESS_PIN)
        prior = lane.read(stress_path)
        target, readings, base, writers, _, _, _, _, stress_pins = inputs(
            week, "TP163-TP104a", check
        )
        if (
            not np.array_equal(people, writers)
            or not np.allclose(base[:, 1], signed(first), equal_nan=True)
            or any(prior["pins"][k] != val for k, val in stress_pins.items())
            or prior["calibration"] != original["calibration"]
        ):
            raise ValueError("Stress roster or parent calibration differs")
        for role, values in scores.items():
            r = precision["textPearson"][role]
            cells = {}
            for name, reading in readings.items():
                ok = np.isfinite(target) & np.isfinite(reading)
                control = np.column_stack((base[ok, 0], values[ok]))
                value = comparison(
                    role + "-stress-" + name,
                    target[ok],
                    reading[ok],
                    control,
                    [1.0, r] if r else None,
                    group=writers[ok],
                    score_names=[name],
                )
                cells[name] = {
                    "observedTexts": int(np.isfinite(values[ok]).sum()),
                    "result": value,
                    "rule": decision(value, prior["pairs"][name]["forms"]["length"]),
                }
            stress[role] = cells
    return {
        "unit": unit,
        "pins": pins,
        "readerOrder": ["W", "B"],
        "agreement": agreement,
        "reliabilities": precision,
        "firstValid": int(np.isfinite(signed(first)).sum()),
        "secondValid": int(np.isfinite(signed(second)).sum()),
        "texts": len(ids),
        **({"agreementRosterTexts": len(ids) + len(extra_ids)} if source == "coso" else {}),
        "primaryTexts": int(take.sum()),
        "primaryWriters": len(y),
        "primary": main,
        "outcomes": names,
        "forecasts": results,
        "storyStress": stress,
        "limit": "Both readers can share errors. Paired means require both ratings on a text. Unobserved controls "
        "receive the training-fold mean. The original calibration and length comparisons stand. "
        "This check covers whole texts only. Dialogue roles may include returning participants.",
    }
