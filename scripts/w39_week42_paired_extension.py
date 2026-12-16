"""TP171. Reuse the registered outcomes, folds, length controls and margins."""

import os
import sys
from functools import partial
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_cards import qualified
from w39_week42_lead import answer_panel, claim_word
from w39_week42_q83_pairs import paired_source
from w39_week42_second import paired_controls, second_answers

COSO_UNIT = "TP171-coso-comparisons"
PINS = {
    "TP163-TP97a": "10ae32b40b85e9b90e5dee6ec9ef7220d909c34a9ac054c754d7c55ef253b99c",
    "TP163-TP97b": "9b8eac6c04d165da3ac98df686c13be804886d8df6e5f015bd4db3eba60ed609",
    "TP163-TP97d": "fb90e48cbead47943232157153f0e478467a3deb7450e6c5d843338ae2533a25",
    "TP171-coso-forecasts": "f3808370c3f22c69510d71717a36a0abd6f506eee4bde99d356e596c30491368",
}


def parent(week, key):
    path = week / "cards" / key / "result.json"
    require_pin(path, PINS[key])
    return lane.read(path)


def align(order, keys, values):
    """Restore the frozen position after combining disjoint reader passes."""
    index = {k: i for i, k in enumerate(keys)}
    if (
        len(order) != len(keys)
        or len(index) != len(order)
        or len(values) != len(keys)
        or set(order) != set(index)
    ):
        raise ValueError("Incomplete or duplicate source keys")
    return np.asarray(values)[[index[k] for k in order]]


def saved(folder, key, pins, run, check):
    check()
    path = folder / (key.replace("/", "-") + ".json")
    binding = {"key": key, "pins": pins}
    if not path.exists():
        lane.write(path, {"binding": binding, "result": run()})
    cell = lane.read(path)
    if cell["binding"] != binding:
        raise ValueError("Different retained source or arm")
    return cell["result"]


def fit_pair(op, y, x, plain, rel, old, cal, **kwargs):
    score = op.run(y, x, plain, rel_b=[1.0, rel] if rel is not None else None, **kwargs)
    if score["rel_b"] is None:
        cal = {**cal, "state": "correction unavailable"}
    return {"result": score, "rule": claim_word(op, score, old, cal)}


def same_survey(census, receipt):
    # Counter keys are integers in memory and strings in the earlier JSON.
    sessions = census["sessionsPerMatchedPerson"]
    counts = {str(k): v for k, v in sessions.items()}
    return (
        len(counts) == len(sessions)
        and {**census, "sessionsPerMatchedPerson": counts} == receipt
    )


def personal_columns(plain, personal, average):
    if plain.shape != (len(personal), 2) or personal.dtype != bool:
        raise ValueError("Invalid personal narrative selector")
    return np.column_stack([average(z[personal]) for z in plain.T])


def coso(week, check, *, halves=False, prompts=False):
    import op_cell_contrast as contrast
    from w39_cards import CHANNELS
    from w39_episodes import GROUPS, group_scores
    from w39_social import SCORES, marked, means, survey
    from w39_source import COSO
    from w39_waves import frozen
    from w39_week42_contrasts import adjust
    from w39_week42_seasons import cleared, season_groups

    social, prompt, season, reference = [parent(week, n) for n in COSO_PARENTS]
    op = qualified(week, "lead")
    sp = social["pins"]
    for path, pin in [
        (week / "cards/TP160-cal-coso/result.json", sp["calibration"]),
        (week / "jobs/Q37" / COSO / "done.json", sp["frozen"]),
        (Path(op.__file__), sp["operator"]),
        (Path(contrast.__file__), prompt["pins"]["operator"]),
    ]:
        require_pin(path, pin)
    if not lane.read(week / "week41/selftests/cell_contrast.json")["passed"]:
        raise ValueError("The registered contrast selftest failed")
    cal = lane.read(week / "cards/TP160-cal-coso/result.json")["sources"]["coso"]
    rows, data = frozen(week, COSO, ("tagLogits", "ten"), check)
    ids = [r["id"] for r in rows]
    writers = np.array([r["writer"] for r in rows])
    people, group = np.unique(writers, return_inverse=True)
    kinds = np.array([r["kind"] for r in rows])
    sessions = np.array([r["session"] for r in rows])
    personal = kinds != "cookie"
    sample = [r for r in rows if r["kind"] != "cookie"]
    first, wp = answer_panel(week, "G50", 8832)
    second, bp = second_answers(week, "coso", list(first))
    other, extra_w, extra_b, extra = paired_source(week, "G56")
    if list(first) != [r["id"] for r in sample] or other != [
        r["id"] for r in rows if r["kind"] == "cookie"
    ]:
        raise ValueError("Changed first-reader order")
    keys = list(first) + other
    first_all = np.vstack((np.asarray(list(first.values()), float), extra_w))
    second_all = np.vstack((second, extra_b))
    scores, agreement, prec = paired_controls(
        first_all, second_all, align(keys, ids, writers)
    )
    if (
        agreement != reference["agreement"]
        or wp != sp["G50"]
        or extra["G56"] != sp["G56"]
        or reference["pins"]["Q82"] != bp
        or extra["Q83"] != reference["pins"]["Q83"]
        or len(rows) != 11775
        or len(people) != 1506
    ):
        raise ValueError("The full matched CoSoWELL appraisal agreement changed")
    y, census = survey(week, rows, people)
    if not same_survey(census, social["counts"]):
        raise ValueError("Changed survey coverage")

    def average(x):
        return means(x, group[personal], len(people))

    readings = {
        "frozen": average(
            group_scores(data["tagLogits"])[personal, GROUPS.index("Belonging")]
        )
    }
    for job, role in (("Q39", "B"), ("G18", "W")):
        require_pin(week / "jobs" / job / COSO / "done.json", sp[job])
        readings[role] = average(marked(week, job, role, sample))
    pins = {n: PINS[n] for n in COSO_PARENTS}
    dest = week / "cards" / COSO_UNIT
    panels = {}
    lengths = np.log([len(r["text"].split()) for r in rows])
    if not np.isfinite(lengths).all():
        raise ValueError("Empty narrative")
    if prompts:
        from w39_week42_parent_pairs import signed
        from w39_week42_social_prompts import compare

        tone = {k: align(ids, keys, z) for k, z in scores.items()}
        tone["W"] = align(ids, keys, signed(first_all))
        return compare(
            week,
            check,
            op,
            kinds,
            people,
            group,
            lengths,
            tone,
            group_scores(data["tagLogits"])[:, GROUPS.index("Belonging")],
            y,
            SCORES,
            pins,
        )
    if halves:
        from w39_week42_panel_checks import social_halves

        features = {
            role: personal_columns(
                np.column_stack((lengths, align(ids, keys, values))), personal, average
            )
            for role, values in scores.items()
        }
        return social_halves(
            week,
            check,
            op,
            y,
            readings["frozen"],
            people,
            SCORES,
            features,
            prec["writerPearson"],
            cal,
            pins,
        )
    for reader, values in scores.items():
        plain = np.column_stack((lengths, align(ids, keys, values)))
        cols = personal_columns(plain, personal, average)
        rel = prec["writerPearson"][reader]
        pairs, groups = {}, {}
        for role, reading in readings.items():
            for j, label in enumerate(SCORES):
                key = role + "-" + label
                old = social["pairs"][key]
                good = np.isfinite(reading) & np.isfinite(y[:, j])
                if good.sum() != old["writers"]:
                    raise ValueError("Unmatched TP97a population")
                estimate_pair = partial(
                    fit_pair,
                    op,
                    y[good, j],
                    reading[good],
                    cols[good],
                    rel,
                    old["forms"]["length"],
                    cal,
                    group=people[good],
                    score_names=[label],
                )
                pairs[key] = saved(dest, reader + "-" + key, pins, estimate_pair, check)
        for theme, original in (("prompt", prompt), ("season", season)):
            for key, before in original["tables"].items():
                ch = key.split("/")[-1]
                z = data["ten"][:, CHANNELS.index(ch)]
                if theme == "prompt":
                    pick = np.isin(kinds, ("future", "past"))
                    left = kinds[pick] == ("future" if ch == "SEEKING" else "past")
                    right = ~left
                    cleared_z, fold = adjust(z[pick], plain[pick], left, writers[pick])
                    strata, who = sessions[pick], writers[pick]
                    if [len(set(who[fold == k])) for k in range(4)] != prompt[
                        "foldWriters"
                    ]:
                        raise ValueError("Prompt folds changed")
                    pleasant = plain[pick, 1]
                else:
                    left, right = season_groups(kinds, sessions)[key.split("/")[0]]
                    cleared_z = cleared(z, plain, left, right, writers)
                    strata, who, pleasant = kinds, group, plain[:, 1]
                result = {}
                for tag, outcome in (
                    ("pleasantness", pleasant),
                    ("adjusted", cleared_z),
                ):
                    estimate_contrast = partial(
                        contrast.run, outcome, left, right, strata, who, B=2000, seed=23
                    )
                    result[tag] = saved(
                        dest,
                        f"{reader}-{theme}-{key}-{tag}",
                        pins,
                        estimate_contrast,
                        check,
                    )
                if any(
                    result["adjusted"][k] != before["comparisons"]["adjusted"][k]
                    for k in ("n_a", "n_b", "n_clusters", "n_strata_used", "B")
                ):
                    raise ValueError("The original contrast groups changed")
                groups[theme + "/" + key] = result
        panels[reader] = {
            "reliability": rel,
            "pairs": pairs,
            "contrasts": groups,
            "missing": int((~np.isfinite(plain[:, 1])).sum()),
        }
    return {
        "unit": COSO_UNIT,
        "parents": pins,
        "agreement": agreement,
        "panels": panels,
        "texts": len(rows),
        "writers": len(people),
        "surveyWriters": census["matchedPeople"],
        "limit": "Personal narratives determine the survey comparisons. Time and season contrasts are descriptive.",
    }


COSO_PARENTS = ("TP163-TP97a", "TP163-TP97b", "TP163-TP97d", "TP171-coso-forecasts")
RUNNERS = {COSO_UNIT: coso}


def measure(week, name, check):
    from w39_cpu import guarded_child

    path = week / "cards" / name / "operator-result.json"
    if not path.exists() and guarded_child(
        [sys.executable, "-B", str(Path(__file__).resolve()), str(week), name], check
    ):
        raise RuntimeError("TP171 comparison did not save its aggregate")
    result = lane.read(path)
    expected = {
        COSO_UNIT: {"B", "mean"},
        "TP171-waves-comparisons": {"swap", "mean"},
        "TP168-TP163-TP94h": {"0", "1"},
        "TP169-TP171-waves-adds": {"mean"},
        "TP168-TP171-waves": {"swap", "mean"},
        "TP168-TP171-coso": {"B", "mean"},
        "TP168-coso-prompts": {"W", "B", "mean"},
    }
    if result["unit"] != name or set(result["panels"]) != expected[name]:
        raise ValueError("Unexpected matched source or reader")
    return result


if __name__ == "__main__":
    from w39_lock import check
    from w39_week42 import use_operators

    wk, name = Path(sys.argv[1]), sys.argv[2]
    use_operators(wk)
    if name == "TP168-TP171-coso":
        RUNNERS[name] = partial(coso, halves=True)
    if name == "TP168-coso-prompts":
        RUNNERS[name] = partial(coso, prompts=True)
    if name in ("TP169-TP171-waves-adds", "TP168-TP171-waves"):
        from w39_week42_panel_checks import event_check

        RUNNERS[name] = partial(event_check, unit=name)
    if name == "TP171-waves-comparisons":
        from w39_week42_wave_extension import UNIT, run

        RUNNERS[UNIT] = run
    if name == "TP168-TP163-TP94h":
        from w39_week42_wave_extension import halves

        RUNNERS[name] = halves
    lane.write(
        wk / "cards" / name / "operator-result.json",
        RUNNERS[name](wk, lambda: check(wk, Path(os.environ["W39_BLOCK_DIR"]))),
    )
