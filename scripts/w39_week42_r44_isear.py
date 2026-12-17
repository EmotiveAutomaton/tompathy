"""TP186 part b. Reuse the original keyed TP175 vectors and rotation seeds."""
import hashlib
import time

import numpy as np
from scipy.special import expit

import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_nulls import heads

TARGETS = {"fear": ["tranquility", "health"], "disgust": ["food"],
           "anger": ["power", "order"], "sadness": ["family"], "shame": ["approval"]}


def adjusted(values, cause, expectation):
    factors = []
    for codes, levels in ((cause, "1234"), (expectation, "123")):
        z = np.array([c if c in set(levels) else "missing" for c in codes])
        factors.append(np.eye(len(np.unique(z)))[np.unique(z, return_inverse=True)[1]])
    design = np.column_stack(factors)
    return values - design @ np.linalg.lstsq(design, values, rcond=None)[0]


def decide(rows):
    if any(r["call"] == "missed" for r in rows):
        return "missed"
    if len(rows) == 6 and all(r["call"] == "met" and r["d"]["est"] > r["band"] for r in rows):
        return "met"
    return "could not say"


def measure(week, name, dest, check):
    from tompathy_engine.packs.trigger import TAGS
    from w39_week42_topup_bindings import isear_rows
    from w39_week42_topup_isear import original_heads
    start = time.monotonic()
    cards = week / "cards"
    qual = lane.read(cards/"TP183-qualify-workstation/result.json")["selftests"]["operators"]["diff"]
    require_pin(week/"bundle44/ops/op_diff.py", qual["sha256"])
    import op_diff as op
    require_pin(__import__("pathlib").Path(op.__file__), qual["sha256"])
    cal = cards/"TP186-b-cal/result.json"
    require_pin(cal, "110499a6b2dc19773d0ede4ba0789b3e417f7e081ffa54ffa8945e2c292ad594")
    if not qual["passed"] or "# m_d\t0.061059" not in lane.read(cal)["notes"]:
        raise ValueError("Unqualified contrast")
    meta = week.parent/"person-teacher/cb/isear-meta.json"
    require_pin(meta, "3fa1f9025cfa2157baeb7fdddb642e7e574c312e7c7f6915ac021954424c12a4")
    ids, people, codes, _, expect, _, cause = zip(*isear_rows(meta), strict=True)
    people = np.asarray(people)
    groups = lane.read(cards/"TP185-bind/result.json")["groups"]
    labels = np.array([groups[k]["feeling"] for k in codes])
    _, mapped, weights, bias, _ = original_heads(week)
    parent = lane.read(cards/"TP175-event/result.json")["pins"]
    batches, vectors, scores = [], [], []
    frozen = lane.read(cards/"TP175-bind/result.json")["frozenBatchPins"]
    for i in range(0, len(ids), 128):
        check()
        key = f"{i:07d}.npz"
        path = cards/"TP175-event/vectors"/key
        batches.append(lane.pin(path))
        old = meta.parent/"frozen-b/isear"/key
        require_pin(old, frozen[key])
        with np.load(path, allow_pickle=False) as f, np.load(old, allow_pickle=False) as g:
            if not all(np.array_equal(a["ids"], ids[i:i+128]) for a in (f,g)):
                raise ValueError("Alignment mismatch")
            vectors.append(f["vectors"])
            scores.append(g["values"][:, :19])
    if lane.string_pin("|".join(batches)) != parent["batchManifest"] or len(batches) != 60:
        raise ValueError("Different TP175 inputs")
    x, saved = np.vstack(vectors), np.vstack(scores)
    target = name.removeprefix("TP186-b-")
    rows, decisions = [], {}
    levels = sorted(set(labels))
    order = sorted(set(people), key=lambda p: hashlib.sha256(("R42:half:"+str(p)).encode()).digest())
    first = np.isin(people, order[:len(order)//2])
    if len(order) != 1096 or len(levels) != 7 or len(labels) != 7666:
        raise ValueError("Changed cohort")
    if target in ("table", "halves"):
        residual = adjusted(saved, cause, expect)
        for h, mask in ([(0, np.ones(len(labels),bool))] if target == "table" else [(1,first),(2,~first)]):
            for f in levels:
                use = mask & (labels == f)
                for j, tag in enumerate(TAGS):
                    if h and not any(tag in a for a in TARGETS.values()):
                        continue
                    rows.append([h,f,"acceptance" if tag == "belonging" else tag,int(use.sum()),
                                 float(saved[use,j].mean()),float(residual[use,j].mean())])
    else:
        for tag in TARGETS[target]:
            j = list(TAGS).index(tag)
            rot = np.empty((len(labels),201))
            rot[:,0] = saved[:,j]
            for i in range(200):
                check()
                r = heads(weights[mapped], "TP161", "rot", i)
                rot[:,i+1] = expit(x @ r[mapped.index(j)] + bias[j])
            z = adjusted(rot, cause, expect)
            names = [tag]+[str(i) for i in range(200)]
            for g in levels:
                if g == target:
                    continue
                check()
                path = dest/f"{tag}-{g}.json"
                if not path.exists():
                    result = op.run(z, labels, target, g, people, B=2000, n_shuffle=200, seed=0, names=names)
                    col = result["columns"]
                    band = float(np.percentile([col[k]["d"]["est"] for k in names[1:]],95))
                    call = op.verdict(result,"higher",col=tag,m=0.061059)["verdict"]
                    lane.write(path,dict(tag=tag, feeling=target, other=g, band=band, call=call, **col[tag]))
                rows.append(lane.read(path))
            decisions[tag] = decide([r for r in rows if r["tag"] == tag])
    return dict(rows=rows, decisions=decisions, seconds=time.monotonic()-start,
                calibration=lane.pin(cal), batchManifest=parent["batchManifest"], margin=0.061059)
