"""TP287. Prospective partner timing, one CPU, no decoding, no labels leaving W."""

import hashlib
import json
import re
from collections import Counter
from pathlib import Path

import numpy as np
from r49_lock import seed

CLOCK = "7547aa20e3cc3e037fb6877f003abc51cc66b0e5a05a8787efcd123fb9a2c508"
MARGIN = 16  # one ms at 16 kHz, beyond the symmetric conversion filter's support


def verify_clock(keys, ends):
    starts, stops = keys[:, 2], keys[:, 3]
    if (
        ends.shape != stops.shape
        or ends.dtype.kind not in "iu"
        or not np.all(starts < stops)
        or not np.array_equal(
            stops.astype(np.int64), (ends.astype(np.int64) - MARGIN) // 4000
        )
    ):
        raise ValueError("acoustic interval crosses the forecast boundary")
    return int(np.sum(stops < ends // 4000))


def spans(text, other, acoustic):
    """Drop overlaps before constructing the label. Do not borrow any tail sample."""
    ends = np.asarray([b for _, b in other])
    assert np.all(ends[:-1] < ends[1:])
    for j, line in enumerate(text.splitlines()):
        if not line.strip():
            continue
        item = json.loads(line)
        s = item.get("transcript")
        a, b = float(item["start"]), float(item["end"])
        if (
            not isinstance(s, str)
            or not s.strip()
            or not (0 <= a < b and np.isfinite(b))
        ):
            continue
        pos = int(np.searchsorted(ends, b, side="right"))
        if pos == len(ends):
            yield "censored", None
            continue
        lag = other[pos][0] - b
        if lag < 0:
            yield "overlap", None
            continue
        begin, stop = int(np.ceil(4 * a)), int(np.floor(4 * b))
        if begin >= stop or stop > len(acoustic):
            yield "short" if begin >= stop else "pastEnd", None
            continue
        # The symmetric resampler needs future input even for the last sample
        # before an exact tick boundary. Advance neither the label nor its clock.
        end_sample = int(np.floor(b * 16000))
        stop = (end_sample - MARGIN) // 4000
        if stop <= begin:
            yield "filterEdge", None
            continue
        x = acoustic[begin:stop, :22].astype(float)
        voice = np.r_[x.mean(0), x[-1] - x[0]]
        yield "used", (j, begin, stop, b - a, end_sample, s, voice, int(lag <= 1.0))


def split(groups):
    groups = np.asarray(groups, int)
    keys = sorted(np.unique(groups), key=lambda g: seed(f"TP287:fold:{g}"))
    if len(keys) < 10:
        raise ValueError("Need two independent components per fold")
    index = {g: i % 5 for i, g in enumerate(keys)}
    return np.asarray([index[g] for g in groups], int)


def strangers(groups, folds, seconds, rng):
    """Circular shifts at the component level. Match empirical duration ranks within donor."""
    groups, folds, seconds = map(np.asarray, (groups, folds, seconds))
    assert len(set(zip(groups, folds))) == len(set(groups))
    dst = np.full(len(groups), -1, dtype=int)
    for f in range(5):
        values = rng.permutation(np.unique(groups[folds == f]))
        if len(values) < 2:
            raise ValueError("Unpaired fold")
        other = np.roll(values, int(rng.integers(1, len(values))))
        for k, d in zip(values, other, strict=True):
            a, b = [np.flatnonzero(groups == q) for q in (k, d)]
            a = a[np.lexsort((rng.random(len(a)), seconds[a]))]
            b = b[np.lexsort((rng.random(len(b)), seconds[b]))]
            ranks = ((np.arange(len(a)) + 0.5) * len(b) / len(a)).astype(int)
            dst[a] = b[ranks]
    assert (dst >= 0).all() and (groups != groups[dst]).all()
    assert np.array_equal(folds, folds[dst])
    return dst


def cues(seconds, text):
    tokens = re.findall(r"\w+", text.casefold())
    v = np.zeros(68, dtype=float)
    for word in tokens:
        v[seed("TP287:word:" + word) % 64] += 1
    v[-4:] = np.log1p(seconds), np.log1p(len(tokens)), text.count("?"), text.count("!")
    return v


def score(x, y, groups, folds, check):
    """Held log score with one unit of loss per independent component."""
    assert np.isfinite(x).all() and set(y) == {0, 1}
    estimates = np.full(len(y), np.nan)
    for f in range(5):
        check()
        test = folds == f
        train = ~test
        a = x[train]
        _, inverse, counts = np.unique(
            groups[train], return_inverse=True, return_counts=True
        )
        weights = 1.0 / counts[inverse]
        weights *= len(weights) / weights.sum()
        mean = np.average(a, weights=weights, axis=0)
        scale = np.sqrt(np.average((a - mean) ** 2, weights=weights, axis=0)).clip(1e-8)
        z = (a - mean) / scale
        y0 = np.average(y[train], weights=weights)
        lhs = z.T * weights[None, :]
        coef = np.linalg.solve(lhs @ z + 10 * np.eye(a.shape[1]), lhs @ (y[train] - y0))
        estimates[test] = y0 + ((x[test] - mean) / scale) @ coef
    assert np.isfinite(estimates).all()
    p = estimates.clip(0.01, 0.99)
    return np.where(y, np.log(p), np.log1p(-p))


def draw(i, x, voice, y, groups, folds, seconds, baseline, check):
    donor = strangers(
        groups, folds, seconds, np.random.default_rng(seed(f"TP287:swap:{i}"))
    )
    scores = score(np.column_stack((x, voice[donor])), y, groups, folds, check)
    gain = scores - baseline
    grouped = np.array([gain[groups == g].mean() for g in np.unique(groups)])
    rng = np.random.default_rng(seed(f"TP287:swap-bootstrap:{i}"))
    means = grouped[rng.integers(0, len(grouped), (2000, len(grouped)))].mean(1)
    return {
        "donor": donor.astype("i4"),
        "gain": grouped,
        "lower": np.quantile(means, 0.025),
        "mismatch": np.median(np.abs(seconds - seconds[donor])),
    }


def assemble(root, check):
    import word_table_lane as lane
    from r44_workstation import intervals, merge
    from r45_tp259_bind import read_file
    from r47_laugh import roster
    from r49_units import prior

    inputs = prior(root, "TP287-extract")["panels"]["seamless"]
    directory = root / "wave125" / "seamless"
    assert lane.pin(directory / "index.json") == inputs["index"]
    items = lane.read(directory / "index.json")
    base, records, ids = roster(root, check)
    assert len(records) == len(items) == 1652
    rows, counts = [], Counter()
    for i, (rec, (sig, sha, n)) in enumerate(zip(records, items, strict=True)):
        check()
        _, group, first = ids[rec["key"]]
        if not first:
            continue
        path = directory / f"{i:05}.npz"
        assert lane.pin(path) == sha
        with np.load(path, allow_pickle=False) as f:
            assert f["signature"].item() == sig and f["samples"].item() == n
            acoustic = f["acoustic"]
        assert acoustic.shape == (n // 4000, 26) and np.isfinite(acoustic).all()
        text = read_file(base, rec["files"]["transcript"])
        other = merge(intervals(read_file(base, rec["other"])))
        for label, item in spans(text, other, acoustic):
            counts[label] += 1
            if item is None:
                continue
            j, start, end, sec, stamp, utterance, voice, y = item
            rows.append(
                (i, j, start, end, sec, group, cues(sec, utterance), voice, y, stamp)
            )
    assert counts["censored"] == 745 and sum(counts.values()) == 17689
    names = {g: i for i, g in enumerate(sorted({a[5] for a in rows}))}
    if len(names) != 27:
        raise ValueError("Partner coverage changed")
    group = np.array([names[v[5]] for v in rows])
    return {
        "keys": np.asarray([v[:4] for v in rows], dtype="i4"),
        "endSample": np.asarray([v[9] for v in rows], dtype="i8"),
        "seconds": np.array([v[4] for v in rows]),
        "groups": group,
        "folds": split(group),
        "x": np.stack([v[6] for v in rows]),
        "voice": np.stack([v[7] for v in rows]),
        "y": np.array([v[8] for v in rows]),
        "counts": np.array(json.dumps(dict(counts), sort_keys=True)),
    }


def run(root, check):
    import word_table_lane as lane
    from r46_features import batchwrite
    from r49_units import prior

    if lane.pin(Path("docs/exchange/r49/dec30a/CLOCK.md")) != CLOCK:
        raise ValueError("forecast clock protocol changed")
    for name in ("TP287-cal", "TP287-supportgate-cal"):
        if not prior(root, name)["passed"]:
            raise ValueError("Synthetic parent gate failed")
    assert prior(root, "TP287-extract")["panels"]["seamless"]["rows"] == 1652
    target = root / "strangers"
    target.mkdir(exist_ok=True)
    path = target / "matched.npz"
    operator = lane.pin(Path(__file__))
    binding = hashlib.sha256(
        (operator + lane.pin(root / "results/TP287-extract.json")).encode()
    ).hexdigest()
    if not path.exists():
        fresh = assemble(root, check)
        batchwrite(path, binding=binding, **fresh)
    with np.load(path, allow_pickle=False) as f:
        assert f["binding"].item() == binding
        x, voice, y, groups, folds, seconds = [
            f[v] for v in ("x", "voice", "y", "groups", "folds", "seconds")
        ]
        counts = json.loads(f["counts"].item())
        trimmed = verify_clock(f["keys"], f["endSample"])
    baseline = score(x, y, groups, folds, check)
    link = lane.pin(path)
    chain = []
    errors = 0
    mismatch = []
    for i in range(200):
        check()
        file = target / f"null-{i:03}.npz"
        if not file.exists():
            batchwrite(
                file,
                link=link,
                index=i,
                **draw(i, x, voice, y, groups, folds, seconds, baseline, check),
            )
        with np.load(file, allow_pickle=False) as v:
            assert v["index"].item() == i and v["link"].item() == link
            donor = v["donor"]
            assert np.array_equal(folds[donor], folds) and np.all(
                groups[donor] != groups
            )
            assert v["gain"].shape == (27,) and np.isfinite(v["gain"]).all()
            errors += int(v["lower"].item() > 0)
            mismatch.append(v["mismatch"].item())
        chain.append(lane.pin(file))
        if not (i + 1) % 10:
            lane.write(
                Path(__file__).resolve().parent.parent / "progress.json",
                {"unit": "TP287-swap-cal", "done": i + 1, "total": 200},
            )
    return {
        "passed": errors <= 10,
        "false": errors,
        "n": 200,
        "counts": counts,
        "components": 27,
        "matched": link,
        "clock": CLOCK,
        "marginSamples": MARGIN,
        "shortened": trimmed,
        "chain": hashlib.sha256("".join(chain).encode()).hexdigest(),
        "medianAbsoluteMismatchSeconds": float(np.median(mismatch)),
        "resamples": 2000,
    }
