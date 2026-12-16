"""TP193, paired early/late versus alternating prediction skill. No external scores."""
import hashlib
import time
from importlib.util import module_from_spec, spec_from_file_location

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_leg40_slopes import POINT, heldout_rotation_point, panel

SLOPES = "c235d8d09746c66fc0ca8a32a5f8ca37ed77cbc30398bcdfE12acd778242b9a6".lower()


def operator(week):
    path = week/"bundle40/ops/op_person_slopes.py"
    require_pin(path, SLOPES)
    spec = spec_from_file_location("round40_person_slopes", path)
    op = module_from_spec(spec)
    spec.loader.exec_module(op)
    return op


def halves(people, turns):
    ids, start, n = np.unique(people, return_index=True, return_counts=True)
    positions = np.arange(len(people)) - np.repeat(start, n)
    if not np.array_equal(np.repeat(ids, n), people) or not np.array_equal(positions % 2, turns):
        raise ValueError("Capped opening order differs from Q45")
    return (positions >= np.repeat(n//2, n)).astype(int)


def difference(a, b, seed):
    """Resample the union with one multiplicity per writer across both fixed forecasts."""
    ix = np.union1d(a[0], b[0])
    mask = np.zeros((len(ix), 2), dtype=bool)
    y = np.zeros((len(ix), 2))
    for i, (person, gains) in enumerate((a, b)):
        slots = np.searchsorted(ix, person)
        if len(np.unique(slots)) != len(slots) or not np.isfinite(gains).all():
            raise ValueError("Bad writer attribution")
        mask[slots, i] = True
        y[slots, i] = gains
    rng = np.random.default_rng(seed)
    samples = []
    for _ in range(20):
        w = rng.multinomial(len(ix), np.full(len(ix), 1 / len(ix)), size=100)
        counts = w @ mask
        if not counts.all():
            raise ValueError("Undefined arm in a paired writer draw")
        means = (w @ y)/counts
        samples.extend(means[:, 1]-means[:, 0])
    return dict(turnWriters=len(a[0]), datedWriters=len(b[0]), shared=int(mask.all(1).sum()),
                alternating=float(a[1].mean()), dated=float(b[1].mean()),
                difference=float(b[1].mean()-a[1].mean()),
                interval=np.quantile(samples, [.025, .975]).tolist())


def gaps(week):
    from w39_week41_calendar import load, lines, roster, check_order
    path = week/"week41/inputs/relative-opening-days.npz"
    if not path.exists():
        return None
    days, _ = load(week)
    groups = roster(week)
    check_order(week, groups, days)
    lookup = dict(zip((key for group in groups for key in group), days, strict=True))
    result = {}
    for i, keys in enumerate(lines(week / "copies/blog-order.jsonl.gz")):
        if len(keys) < 100:
            continue
        z = np.asarray([lookup[k] for k in keys])
        if (np.diff(z) < 0).any():
            raise ValueError("Capped chronology differs")
        middle = len(z)//2
        result[i] = float(np.median(z[middle:])-np.median(z[:middle]))
    return result


def measure(week, dest, check):
    op = operator(week)
    prior = week/"cards/TP120-first"
    x, basis, labels, rows, counts, _ = panel(week, check)
    idx, person, turn, event, signed, valid = rows
    dated = halves(person, turn)
    distances = gaps(week)
    out = {}
    for name, cohort in (("signed", signed), ("valid", np.ones_like(signed))):
        writers = np.unique(person[cohort])
        if len(writers) != {"signed": 388, "valid": 852}[name]:
            raise ValueError("Wrong roster")
        use = valid & cohort
        code = event[use]
        design = np.zeros((use.sum(), 8))
        marked = np.flatnonzero(code >= 0)
        design[marked, code[marked]] = np.where(code[marked] < 4, 1, -1)
        topicfile = prior/name/"topics.npy"
        topics = np.load(topicfile, allow_pickle=False)
        if len(topics) != cohort.sum() or not np.isin(topics, np.arange(16)).all():
            raise ValueError("Changed saved topics")
        topic = topics[valid[cohort]]
        scores = (x @ basis.T)[idx[use]]
        cells = {}
        for j, channel in enumerate(labels):
            for label, strata in (("plain", None), ("topics", topic)):
                check()
                key = channel + "-" + label
                source = prior/name/"cells"/(key+".json")
                saved = lane.read(source)["result"]["heldout"][POINT]["d"]
                evidence = [heldout_rotation_point(op, scores[:, j], design, person[use],
                            sides[use], strata, writer_gains=True) for sides in (turn, dated)]
                if evidence[0] is None or saved is None or not np.isclose(saved, evidence[0][1].mean(), atol=1e-10, rtol=0):
                    raise ValueError("Alternating control failed to reproduce " + key)
                if evidence[1] is None:
                    cells[key] = {"alternating": saved, "dated": None, "reason": "Too few held-out writers"}
                else:
                    cells[key] = difference(*evidence, 193)
                cells[key].update(original=lane.pin(source), derivedPride=channel.upper()=="PRIDE")
        out[name] = dict(cells=cells, writers=len(writers), topicsPin=lane.pin(topicfile),
                         openings={k:np.bincount(split[use], minlength=2).tolist()
                                   for k, split in (("alternating", turn), ("dated", dated))},
                         dayGapQuartiles=None if distances is None else np.quantile(
                             [distances[i] for i in writers], [.25, .5, .75]).tolist())
    return dict(rosters=out, census=counts, operator=SLOPES, parent=lane.pin(prior/"result.json"),
                limit="Descriptive. Split before filtering invalid readings, odd opening to later half. Paired intervals condition on fitted forecasts. PRIDE depends on the other scores and tags. Neither arm uses a writer self-rating.")


def rotation_budget(seconds):
    """Project the ten completed directions, including setup, before starting direction 11."""
    if not np.isfinite(seconds) or seconds <= 0:
        raise ValueError("Missing ten-rotation clock")
    hours = seconds * 20 / 3600
    return dict(firstTenSeconds=seconds, projectedHours=hours, stop=hours > 12)


def rotation_summary(original, later, observed):
    """Subtract within direction before summarizing. A short pilot has no control band."""
    if len(later) not in (10, 200) or len(original) != 200:
        raise ValueError("Unexpected rotation count")
    earlier = np.asarray(original[:len(later)], dtype=float)
    dated = np.asarray(later, dtype=float)
    if not np.isfinite(earlier).all() or np.isinf(dated).any():
        raise ValueError("Nonfinite control")
    good = np.isfinite(dated)
    delta = dated[good] - earlier[good]
    def band(values):
        return np.quantile(values, [.025, .5, .975]).tolist() if good.sum() == 200 else None
    return dict(finite=int(good.sum()), alternating=band(earlier), dated=band(dated),
                difference=band(delta), observedDifference=observed["difference"],
                derivedPride=observed["derivedPride"])


def rotations(week, dest, check):
    """IE. Use TP120's exact signed rotations. Only the chronological fit is new."""
    from rapid_nulls import heads
    from w39_leg40 import write

    start = time.monotonic()
    old = week/"cards/TP120-rotated"
    prior = week/"cards/TP193-early-late/result.json"
    require_pin(old/"result.json", "885bdcef43d4a052809e6130ed3ec0a8fc739e6672d6180579f15e792b78c732")
    require_pin(prior, "f8140d946398749fd6419048760ada194a7eb7cf007f4f7668945a5e5e965e31")
    controls = lane.read(old/"result.json")
    parent = lane.read(prior)["rosters"]["signed"]
    op = operator(week)
    x, basis, labels, rows, counts, _ = panel(week, check)
    idx, person, turn, event, signed, valid = rows
    if counts != controls["counts"] or parent["writers"] != 388 or len(labels) != 10:
        raise ValueError("Changed signed roster")
    dated = halves(person, turn)
    use = signed & valid
    codes = event[use]
    design = np.zeros((use.sum(), 8))
    marked = np.flatnonzero(codes >= 0)
    design[marked, codes[marked]] = np.where(codes[marked] < 4, 1, -1)
    path = week/"cards/TP120-first/signed/topics.npy"
    require_pin(path, parent["topicsPin"])
    topic = np.load(path, allow_pickle=False)[valid[signed]]
    cells = {ch+"-"+k: (j, groups) for j, ch in enumerate(labels)
             for k, groups in (("plain", None), ("topics", topic))}
    if set(cells) != set(parent["cells"]):
        raise ValueError("Different channel keys")
    original = {}
    for key in cells:
        check()
        values = [lane.read(old/"signed"/f"rotation-{i:03}"/(key+".json")) for i in range(200)]
        ref = controls["tables"]["signed/"+key.replace("-", "/")]
        if ref["finite"] != 200 or not np.allclose(
                np.quantile(values, [.025, .975]), ref["band"], atol=1e-12, rtol=0):
            raise ValueError("Alternating band differs for " + key)
        original[key] = values
    control_pin = hashlib.sha256(np.asarray(list(original.values()), dtype="<f8").tobytes()).hexdigest()
    results = {k: [] for k in cells}
    duration = 0.
    for i in range(200):
        check()
        path = dest/f"rotation-{i:03}.json"
        if not path.exists():
            scores = (x @ heads(basis, "TP120", "rot", i).T)[idx[use]]
            result = {}
            for key, (j, groups) in cells.items():
                check()
                if i == 0:
                    reproduced = heldout_rotation_point(op, scores[:, j], design, person[use], turn[use], groups)
                    if reproduced is None or not np.isclose(reproduced, original[key][i], atol=1e-10, rtol=0):
                        raise ValueError("First direction differs for " + key)
                result[key] = heldout_rotation_point(op, scores[:, j], design, person[use], dated[use], groups)
            write(path, dict(index=i, controlPin=control_pin, result=result, seconds=time.monotonic()-start))
        saved = lane.read(path)
        if saved["index"] != i or saved["controlPin"] != control_pin or set(saved["result"]) != set(cells):
            raise ValueError("Changed rotation checkpoint")
        for key in cells:
            results[key].append(saved["result"][key])
        duration += saved["seconds"]
        start = time.monotonic()
        if i == 9:
            clock = rotation_budget(duration)
            write(dest/"pilot.json", clock)
            print("TP193 rotation timing", clock, flush=True)
            if clock["stop"]:
                break
    tables = {k: rotation_summary(original[k], results[k], parent["cells"][k]) for k in cells}
    return dict(writers=388, rotations=i+1, timing=clock, seconds=duration, tables=tables,
                controlPin=control_pin, rotatedParent=lane.pin(old/"result.json"),
                observedParent=lane.pin(prior), operator=SLOPES, reproducedFirstDirection=20,
                limit="Signed roster only. Bands are paired rotation quantiles, not writer intervals. "
                      "Dated minus alternating. PRIDE is derived. No decision or writer self-rating.")
