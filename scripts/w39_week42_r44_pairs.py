"""TP185. Within-person comparisons on the two retained event instruments."""
import importlib.util
import itertools
import time

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_r44 import BUNDLE_PIN
from w39_week42_r44_bind import EVENTS

FEELINGS = ("joy", "fear", "anger", "disgust", "shame", "guilt")
FIRST = ("other_responsblt", "self_control", "predict_conseq")
PAIRS = "dc7750ce313349b89eddaf29e0a1d989efc4a3e7ec8cd885a5c5ddfe22e5d79c"


def binary_label_bounds(notes):
    fields = [line.split("\t") for line in notes if line.startswith("# two\t")]
    margin, = [float(r[2]) for r in fields if r[1] == "m_label"]
    size, = [r[4] for r in fields if r[1].startswith("smallest planted difference ")
             and r[3] == "in log odds"]
    size = None if size == "none" else float(size)
    if not np.isfinite(margin) or (size is not None and size not in (.1, .2, .3, .5)):
        raise ValueError("Unbound binary calibration")
    return margin, size


def coping(week, dest, check):
    """Apply the unchanged six-indicator TP185 call separately to each option."""
    from w39_week42_r44_cal import configuration
    from w39_week42_r44_bind import decide_coping

    start = time.monotonic()
    folder = week / "cards"
    parent = folder / "TP185-cal-coping/result.json"
    control = lane.read(parent)
    decision = lane.read(folder / "TP185-coping-table/result.json")
    expected = decide_coping(lane.read(folder / "TP185-bind/result.json"))
    if not expected["passed"] or any(decision[k] != v for k, v in expected.items()):
        raise ValueError("Coping options are closed")
    op, qualification = operator(week, "workstation")
    _, _, settings, inputs = configuration(week, "TP185-cal-coping")
    pins = dict(inputs, operator=PAIRS, qualification=qualification,
                script=lane.pin(week / "bundle44/pf_labels.py"))
    if control["state"] != "complete" or control["settings"] != settings or control["pins"] != pins:
        raise ValueError("Need this roster's completed coping calibration")
    tsv = parent.with_name("pf_labels.tsv")
    require_pin(tsv, control["tablePin"])
    notes = [s for s in tsv.read_text().splitlines() if s.startswith("#")]
    if notes != control["notes"]:
        raise ValueError("Calibration footer differs")
    margin, size = binary_label_bounds(notes)
    answers, labels, people, source = projection(week)
    if set(labels) != {*FEELINGS, "sadness"}:
        raise ValueError("All seven feelings must bind")
    x = np.column_stack([labels == name for name in FEELINGS]).astype(float)
    options = {}
    for code in range(1, 6):
        check()
        key = str(code)
        output = dest / ("option-" + key + ".json")
        binding = dict(calibration=lane.pin(parent), source=source, option=code, operator=PAIRS)
        if not output.exists():
            c = answers["coping"]
            y = np.where(np.isfinite(c), (c == code).astype(float), np.nan)
            result = op.run(y, x, people, x_names=list(FEELINGS),
                            contrasts={"anger_minus_fear": {"anger": 1, "fear": -1}},
                            n_shuffle=200, seed=0, linear=False)
            counts = inventory(y, people, labels)
            if not result["void"] and result["counts"]["strata_in_pairs"] != counts["differing"]:
                raise ValueError("Different set of informative respondents")
            lane.write(output, dict(binding=binding, sample=counts, result=result))
        saved = lane.read(output)
        if saved["binding"] != binding:
            raise ValueError("A preserved option has a different binding")
        options[key] = saved
    decisions = {name: op.verdict(options["1"]["result"], name, "below", m=margin, s_min=size)
                 for name in ("anger", "fear")}
    return dict(reference="sadness", decisions=decisions, options=options, m_label=margin,
                s_label=size, pins=pins, calibration=lane.pin(parent), seconds=time.monotonic()-start,
                description="Reverse anger_minus_fear for fear versus anger on each option. "
                            "Code 5 also describes anger versus sadness and fear.",
                limit="The names of the five codes come from two papers read second hand, "
                      "and the data confirm only that the joy reports fall on codes 4 and 5.")


def operator(week, host):
    path = week / "cards" / ("TP183-qualify-"+host) / "result.json"
    proof = lane.read(path)
    entry = proof["selftests"]["operators"]["pairs"]
    if proof["bundlePin"] != BUNDLE_PIN or not entry["passed"] or entry["sha256"] != PAIRS:
        raise ValueError("Unqualified pairs operator")
    source = week/"bundle44/ops/op_pairs.py"
    require_pin(source, PAIRS)
    spec = importlib.util.spec_from_file_location("registered_pairs", source)
    op = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(op)
    return op, lane.pin(path)


def fit(op, y, feeling, writer, names):
    labels = np.asarray(feeling)
    if set(labels) != {*names, "sadness"} or len(set(names)) != len(names):
        raise ValueError("Expected sadness as the sole reference")
    x = np.column_stack([labels == label for label in names]).astype(float)
    contrasts = {a+"_minus_"+b: {a: 1, b: -1} for a, b in itertools.combinations(names, 2)}
    if "fear_minus_anger" in contrasts:
        del contrasts["fear_minus_anger"]
        contrasts["anger_minus_fear"] = {"anger": 1, "fear": -1}
    return op.run(y, x, writer, x_names=list(names), contrasts=contrasts, n_shuffle=200,
                  seed=0, linear=False)


def inventory(y, writer, feeling):
    valid = np.isfinite(y)
    people, group = np.unique(np.asarray(writer)[valid], return_inverse=True)
    smallest = np.full(len(people), np.inf)
    largest = np.full(len(people), -np.inf)
    np.minimum.at(smallest, group, y[valid])
    np.maximum.at(largest, group, y[valid])
    return dict(reports=len(y), valid=int(valid.sum()), writers=len(np.unique(writer)),
                validWriters=len(people), differing=int((largest > smallest).sum()),
                byFeeling={str(f): int((valid & (feeling == f)).sum()) for f in np.unique(feeling)})


def projection(week):
    from w39_week42_topup_bindings import isear_rows

    parent = week/"cards/TP185-bind/result.json"
    bind = lane.read(parent)
    meta = week.parent/"person-teacher/cb/isear-meta.json"
    require_pin(meta, "3fa1f9025cfa2157baeb7fdddb642e7e574c312e7c7f6915ac021954424c12a4")
    projection = parent.parent/"coping.jsonl"
    require_pin(projection, bind["alignmentPin"])
    import json
    coping = list(map(json.loads, projection.read_bytes().splitlines()))
    ids, people, code, pleasant, expect, intensity, cause = zip(*isear_rows(meta), strict=True)
    if (len(ids) != bind["rows"] or len(set(people)) != bind["respondents"]
            or [k for k, _ in coping] != list(ids)):
        raise ValueError("ISEAR report or respondent alignment changed")
    labels = np.array([bind["groups"][f]["feeling"] for f in code])
    def values(codes, valid, yes=None):
        return np.array([np.nan if z not in valid else int(z) if yes is None else int(z in yes)
                         for z in codes], dtype=float)
    answers = dict(other=values(cause, set("1234"), {"2", "3"}),
                   self=values(cause, set("1234"), {"1"}),
                   expect=values(expect, set("123")), intensity=values(intensity, set("1234")),
                   pleasantness=values(pleasant, set("123")), coping=values([r[1] for r in coping], set("12345")))
    for label, field in (("other", "cause"), ("expect", "expect"), ("coping", "coping")):
        if int(np.isnan(answers[label]).sum()) != bind["missing"][field]:
            raise ValueError("Projection missingness changed")
    return answers, labels, np.asarray(people), lane.pin(parent)


def description(week, name, check):
    start = time.monotonic()
    field = name.split("-", 2)[2]
    first = name.startswith("TP185-first-")
    op, qualification = operator(week, "spark" if first else "workstation")
    check()
    if first:
        from w39_event import RATINGS

        if field not in FIRST:
            raise ValueError(field)
        path = week/"copies/events.npz"
        require_pin(path, EVENTS)
        names = ("anger", "fear")
        with np.load(path, allow_pickle=False) as source:
            feelings = source["emotion"]
            ok = np.isin(feelings, [*names, "sadness"])
            labels = feelings[ok]
            people = source["writer"][ok]
            y = source["Y"][ok, RATINGS.index(field)].astype(float)
        if len(labels) != 1650 or not np.all(np.isin(y[np.isfinite(y)], np.arange(1, 6))):
            raise ValueError("Unexpected three-feeling panel or rating")
        pin = EVENTS
    else:
        if field not in ("other", "self", "expect", "intensity", "pleasantness"):
            raise ValueError(field)
        names = FEELINGS
        answers, labels, people, pin = projection(week)
        y = answers[field]
    check()
    counts = inventory(y, people, labels)
    result = fit(op, y, labels, people, names)
    if not result["void"] and result["counts"]["strata_in_pairs"] != counts["differing"]:
        raise ValueError("Writer count differs from independently enumerated pairs")
    return dict(field=field, sample=counts, reference="sadness", result=result, sourcePin=pin,
                qualification=qualification, operator=PAIRS, seconds=time.monotonic()-start,
                limit="Within-person association only. No calibrated decision. "
                      "The coefficients use the stored order and the reference is sadness.")

def crosscheck(week, name, check):
    import hashlib
    from sklearn.linear_model import LogisticRegression
    start = time.monotonic()
    op, qualification = operator(week, "workstation")
    data, labels, people, source = projection(week)
    x = np.column_stack([labels == label for label in FEELINGS]).astype(float)
    parent = week/"cards/TP185-cause/result.json"
    cause = lane.read(parent)
    if cause["sourcePin"] != source:
        raise ValueError("Source mismatch")
    rows = []
    if name == "TP185-replay":
        y = data["other"]
        features, weights = [], []
        for person in np.unique(people):
            ids = np.flatnonzero((people == person) & np.isfinite(y))
            for i, j in itertools.combinations(ids, 2):
                if y[i] == y[j]:
                    continue
                delta = np.sign(y[i]-y[j])*(x[i]-x[j])
                features.extend([delta, -delta])
                weights.extend([abs(y[i]-y[j])/(len(ids)-1)]*2)
        check()
        if len(weights) != 2*cause["result"]["counts"]["pairs"]:
            raise ValueError("Pair count mismatch")
        fit2 = LogisticRegression(penalty=None, fit_intercept=False, tol=1e-10, max_iter=1000)
        fit2.fit(features, [1, 0]*(len(weights)//2), sample_weight=weights)
        if fit2.n_iter_[0] >= 1000:
            raise ValueError("Replay did not converge")
        for k, value in zip(FEELINGS, fit2.coef_[0], strict=True):
            a = cause["result"]["coef"][k]["est"]
            rows.append([k, a, float(value), round(a,3) == round(float(value),3)])
    else:
        order = sorted(set(people), key=lambda k: hashlib.sha256(("R42:half:"+str(k)).encode()).digest())
        first = np.isin(people, order[:len(order)//2])
        for half, mask in enumerate((first, ~first), 1):
            for field, tests in [("other", ["anger","anger_minus_fear"]),
                                 ("expect", ["anger_minus_fear"]), ("coping", ["anger","fear"])]:
                check()
                y = data[field][mask]
                if field == "coping":
                    y = np.where(np.isfinite(y), (y == 1).astype(float), np.nan)
                r = op.run(y, x[mask], people[mask], x_names=list(FEELINGS),
                           contrasts={"anger_minus_fear":{"anger":1,"fear":-1}},
                           n_shuffle=200, seed=0, linear=False)
                for k in tests:
                    z = r["contrast" if k.endswith("fear") and k != "fear" else "coef"].get(k,{})
                    rows.append([half, field, k, len(set(people[mask])), r["counts"].get("pairs"),
                                 z.get("est"), z.get("lo"), z.get("hi"), r["reason"]])
    return dict(rows=rows, sourcePin=source, causePin=lane.pin(parent), qualification=qualification,
                seconds=time.monotonic()-start)
