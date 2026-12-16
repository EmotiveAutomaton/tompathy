"""TP193, paired early/late versus alternating prediction skill. No external scores."""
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
