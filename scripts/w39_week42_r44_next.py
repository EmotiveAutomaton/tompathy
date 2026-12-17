"""Additional CPU units for the queue after the December 16 interrupt."""
import csv
import importlib.util
import time
from collections import Counter
from contextlib import chdir

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_r44 import BUNDLE_PIN
from w39_week42_r44_bind import EVENTS, digest


def differences(notes, form, contrast):
    selector = "m_contrast" if contrast else "m_label"
    suffix = "in log odds, the contrast" if contrast else "in log odds"
    entries = [row.split("\t") for row in notes if row.startswith("# "+form+"\t")]
    m, = [float(x[2]) for x in entries if x[1] == selector]
    size, = [x[4] for x in entries if x[1].startswith("smallest planted difference ") and x[3] == suffix]
    size = None if size == "none" else float(size)
    if not np.isfinite(m) or (size is not None and size not in (.1, .2, .3, .5)):
        raise ValueError("Unexpected calibrated scale or size")
    return dict(m=m, s_min=size)


def answers(week, name, check):
    from w39_week42_r44_cal import configuration
    from w39_week42_r44_pairs import FEELINGS, PAIRS, inventory, operator, projection

    start = time.monotonic()
    field = {"TP185-cause": "other", "TP185-expect": "expect"}[name]
    cal = name.replace("-", "-cal-")
    proof = week/"cards"/cal/"result.json"
    saved = lane.read(proof)
    op, qualification = operator(week, "workstation")
    _, _, settings, pins = configuration(week, cal)
    pins.update(operator=PAIRS, qualification=qualification, script=lane.pin(week/"bundle44/pf_labels.py"))
    if saved["state"] != "complete" or saved["settings"] != settings or saved["pins"] != pins:
        raise ValueError("Mismatched TP185 calibration")
    path = proof.with_name("pf_labels.tsv")
    require_pin(path, saved["tablePin"])
    notes = [line for line in path.read_text().splitlines() if line.startswith("#")]
    if notes != saved["notes"]:
        raise ValueError("Unbound calibration margins")
    form = "two" if field == "other" else "three"
    bounds = {"anger_minus_fear": differences(notes, form, True)}
    if field == "other":
        bounds["anger"] = differences(notes, form, False)
    data, labels, writers, source = projection(week)
    if set(labels) != {*FEELINGS, "sadness"}:
        raise ValueError("Unexpected source")
    y = data[field]
    sample = inventory(y, writers, labels)
    x = np.column_stack([labels == label for label in FEELINGS]).astype(float)
    check()
    result = op.run(y, x, writers, x_names=list(FEELINGS),
                    contrasts={"anger_minus_fear": {"anger": 1, "fear": -1}},
                    n_shuffle=200, seed=0, linear=False)
    if not result["void"] and result["counts"]["strata_in_pairs"] != sample["differing"]:
        raise ValueError("Contributing respondents differ")
    verdicts = {k: op.verdict(result, k, "above", which="coef" if k == "anger" else "contrast", **v)
                for k, v in bounds.items()}
    return dict(sample=sample, result=result, decisions=verdicts, calibration=lane.pin(proof),
                margins=bounds, seconds=time.monotonic()-start, reference="sadness", sourcePin=source,
                limit="Reported responsibility and expectation are associations within respondents.")


def choice_groups(original, choices):
    if choices.shape != (len(original), 5):
        raise ValueError("Expected five independent answers per event")
    unanimous = np.all(choices == choices[:, :1], axis=1)
    right = np.all(choices == original[:, None], axis=1)
    scope = right | ~unanimous
    misses = {}
    for key in np.unique(original):
        selected = choices[original == key]
        misses[str(key)] = dict(sorted(Counter(selected[selected != key].tolist()).items()))
    return scope, right, misses


def nearest(week, check):
    import pandas as pd
    from w39_event import RATINGS

    start = time.monotonic()
    parent = week.parents[1]/"docs/exchange/r42/block-91/results/TP187-bind.json"
    require_pin(parent, "9b54935d095c729b5adc6afe73b73b33d5cc3c3dd92e5ee21fba3359b9ad9268")
    census = lane.read(parent)["aggregate"]
    qual = week/"cards/TP183-qualify-workstation/result.json"
    test = lane.read(qual)
    head = test["selftests"]["operators"]["diff"]
    if not head["passed"] or test["bundlePin"] != BUNDLE_PIN or census["ratingsPin"] != EVENTS:
        raise ValueError("Unqualified difference operator or changed source")
    path = week/"bundle44/ops/op_diff.py"
    require_pin(path, head["sha256"])
    spec = importlib.util.spec_from_file_location("r44_diff", path)
    op = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(op)
    raw = week.parent/"readers/data/crowd-enVent2023/corpus/crowd-enVent_validation.tsv"
    require_pin(raw, census["sourcePin"])
    events = week/"copies/events.npz"
    require_pin(events, EVENTS)
    check()
    table = pd.read_csv(raw, sep="\t", quoting=csv.QUOTE_NONE, dtype=str, keep_default_na=False,
                        usecols=["text_id", "original_emotion", "emotion"]).sort_values("text_id")
    if len(table) != 6000 or not table.groupby("text_id").size().eq(5).all():
        raise ValueError("Changed onlooker counts")
    with np.load(events, allow_pickle=False) as f:
        lookup = {h: i for i, h in enumerate(f["id"].tolist())}
        ix = [lookup[digest("R37:23:envent:"+k)] for k in table.text_id.iloc[::5]]
        writer, y, names = f["writer"][ix], f["Y"][ix], f["emotion"][ix]
        if not table.emotion.isin(set(f["emotion"].tolist())).all():
            raise ValueError("Unexpected onlooker code")
    if not np.array_equal(np.repeat(names, 5), table.original_emotion.to_numpy()) or len(set(ix)) != 1200:
        raise ValueError("Misaligned original prompts")
    scope, right, misses = choice_groups(names, table.emotion.to_numpy().reshape(1200, 5))
    check()
    _, people = np.unique(writer[scope], return_inverse=True)
    result = op.run(y[scope], right[scope].astype(int), 1, 0, people, B=2000, n_shuffle=200,
                    seed=0, names=RATINGS)
    return dict(allCorrect=int(right.sum()), split=int((scope & ~right).sum()),
                unanimousOther=int((~scope).sum()), misses=misses, ratings=result,
                inputs=dict(parent=lane.pin(parent), operator=head["sha256"], qualification=lane.pin(qual)),
                seconds=time.monotonic()-start,
                limit="All five correct minus split opinions. Unanimous other choices count as misses only. "
                      "These descriptions make no calibrated claim.")


def match_call(fit, control):
    if not control["passed"] or min(fit["retained"]) < .5:
        return "could not say"
    if fit["hi"][2] < -control["margin"]:
        return "met"
    # A planted noise amplitude is not a cutoff in the observed correlation difference.
    if fit["lo"][2] >= 0:
        return "missed"
    return "could not say"


def matched(week, check):
    from tompathy_engine.eval.readers.week_anxiety import load_inputs
    from w39_week42_anxiety_adjusted import PARENT
    from w39_week42_chat_audits import controls
    from w39_week42_r44_match import SIZES, WORDS, WRITERS, panel, summary

    start = time.monotonic()
    repo = week.parents[1]
    prior = week/"cards/TP181-TP55/result.json"
    require_pin(prior, "cf42a0aafd09440d0ab5499568238c31cc2445368bc7c1fb268e753eaca4d1e5")
    original = lane.read(prior)
    path = repo/"docs/exchange/r42/block-108/results/TP191-cal.json"
    require_pin(path, "27852926dff0b02b34f226348556379e31fc51d44bb10581d89182aeb0890caa")
    cal = lane.read(path)["aggregate"]
    decision = summary(cal["table"])
    if not decision["passed"] or any(cal[k] != v for k, v in decision.items()):
        raise ValueError("Matching simulation is incomplete")
    card = repo/"engine/validation/readers-tp55-2026-11.json"
    require_pin(card, PARENT)
    with chdir(repo):
        frame, tags, _, _, sources = load_inputs(check)
    plain, pins = controls(week, frame)
    if (sources != lane.read(card)["sources"] or pins != original["readerPins"] or
            original["parentPin"] != PARENT or len(frame) != 24850 or frame.writer.nunique() != 810):
        raise ValueError("Different situations or controls")
    roster = tuple(WORDS) + tuple(sorted(set(frame.label)-set(WORDS)))
    labels = np.array([roster.index(x) for x in frame.label])
    for j, (n, k) in enumerate(zip(SIZES, WRITERS, strict=True)):
        if int((labels == j).sum()) != n or frame.writer[labels == j].nunique() != k:
            raise ValueError("Assigned word counts changed")
    fit = panel(tags, labels, frame.writer.to_numpy(), plain[:, 0], plain[:, 1], check)
    return dict(matched=fit, verdict=match_call(fit, cal), control=decision, calibration=lane.pin(path),
                prior=lane.pin(prior), regression=original["adjusted"]["profileDifference"],
                seconds=time.monotonic()-start, draws=2000, provisional=True,
                limit="The direction was chosen after seeing this sample. The planted scale is not a "
                      "correlation difference. Intervals spanning zero remain inconclusive.")

