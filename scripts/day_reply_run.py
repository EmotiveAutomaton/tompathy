"""Measure the two registered reply tables twice on Spark's existing one-thread CPU lane."""

import argparse
import hashlib
import sys
from pathlib import Path

import day_topic_spark as host
import word_table_lane as lane

JOB = "TP79-directed"
OUT = host.DAY / (JOB + "-a")
Q33 = "3f969483be34421e9ce2a0a03f9daf48dfb5e855a958bcce47c03fa936b026c4"


def threshold(scores, calibrate):
    import numpy as np

    selected = scores[calibrate]
    q = float(np.quantile(selected, 0.9))
    # Check the linear percentile against the adjacent calibration order statistics.
    lower, remainder = divmod(9 * (len(selected) - 1), 10)
    upper = min(lower + 1, len(selected) - 1)
    xs = np.partition(selected, [lower, upper])
    alternate = xs[lower] + (xs[upper] - xs[lower]) * remainder / 10
    if abs(q - alternate) > 1e-10 or np.any((scores > q) != (scores > alternate)):
        raise ValueError("Threshold or tied score membership differs")
    return q, scores > q


def distributions(draws):
    import numpy as np
    from day_reply_pairs_b import band

    arr = np.asarray(draws, float)
    result = []
    for endpoint in range(2):
        row = []
        for j in range(6):
            v = arr[:, endpoint, j]
            other = band(v)
            v = v[np.isfinite(v)]
            quant = np.quantile(v, [0.025, 0.5, 0.975]).tolist() if len(v) else None
            if len(v):
                direct = np.sort(v)
                check = np.interp(
                    np.array([0.025, 0.5, 0.975]) * (len(v) - 1),
                    np.arange(len(v)),
                    direct,
                )
                if not np.allclose(check, quant, atol=1e-12, rtol=0):
                    raise ValueError("Control quantiles differ")
            row.append(
                {
                    "valid": len(v),
                    "band": quant,
                    "se": float(np.std(v, ddof=1)) if len(v) > 1 else None,
                }
            )
            if (
                other["valid"] != row[-1]["valid"]
                or (
                    len(v)
                    and not np.allclose(
                        other["band"], row[-1]["band"], atol=1e-12, rtol=0
                    )
                )
                or (len(v) > 1 and abs(other["se"] - row[-1]["se"]) > 1e-12)
            ):
                raise ValueError("Independent uncertainty calculations differ")
        result.append(row)
    return result


def compute(check):
    import day_reply_pairs as first
    import day_reply_pairs_b as second
    import numpy as np
    from day_reply_source import source
    from rapid_nulls import heads

    def guarded():
        check()
        if any((host.DAY / k / "STOP").exists() for k in ("archive", "archive-b")):
            raise RuntimeError("Archive queue STOP")

    data, x, direction, trained, src = source(guarded)
    people = data["person"]
    flags = data["admin"]
    graph = []
    for method in (first, second):
        design, census = method.prepare(
            *(data[k] for k in ("parent", "person", "conv", "blank", "held"))
        )
        graph.append((method, design, census))
    if graph[0][2] != graph[1][2]:
        raise ValueError("Directed cohorts disagree")
    cut, high = threshold(trained, ~data["held"])
    src.update(
        graph[0][2],
        threshold=cut,
        calibrationHigh=int(sum(high & ~data["held"])),
        calibrationMessages=int(sum(~data["held"])),
        heldHigh=int(sum(high & data["held"])),
        speakers=len(data["speakerEdits"]),
        blank=int(data["blank"].sum()),
    )
    lane.write(OUT / "census.json", src)

    deck = OUT / "private-designs"
    deck.mkdir()

    def measure(mask, admin, name):
        # Both statistical builds consume the same fixed high-score and rank assignment.
        path = deck / (name + ".npz")
        with path.open("xb") as stream:
            np.savez_compressed(
                stream, high=np.packbits(mask), admin=np.packbits(admin)
            )
        tables = []
        for m, g, _ in graph:
            with np.load(path, allow_pickle=False) as saved:
                frozen = [
                    np.unpackbits(saved[k], count=len(mask)).astype(bool)
                    for k in ("high", "admin")
                ]
            tables.append(m.counts(g, *frozen))
        if not np.array_equal(*tables):
            raise ValueError("Endpoint cell counts disagree")
        diff = [m.contrasts(t) for (m, _, _), t in zip(graph, tables, strict=True)]
        np.testing.assert_allclose(*diff, atol=1e-12, rtol=0, equal_nan=True)
        return tables[0], diff[0]

    raw, point = measure(high, flags, "trained")
    if not np.isfinite(point).all():
        raise ValueError("Missing trained condition or relation")
    weighted = [m.per_writer(g, high, flags, people) for m, g, _ in graph]
    np.testing.assert_array_equal(weighted[0][0], weighted[1][0])
    np.testing.assert_array_equal(weighted[0][1], weighted[1][1])
    weights = weighted[0][0]
    n = len(weights)
    sampler = np.random.default_rng(23)
    independent_sampler = np.random.default_rng(23)
    draws = []
    for _ in range(100):
        guarded()
        freq = sampler.multinomial(n, np.full(n, 1 / n), size=20)
        pooled = (freq @ weights.reshape(n, -1)).reshape(-1, 2, 3, 2, 2)
        a = first.contrasts(pooled)
        b = second.weighted_draws(weighted[1][0], independent_sampler, len(freq))
        np.testing.assert_allclose(a, b, atol=1e-12, rtol=0, equal_nan=True)
        draws.extend(a)
    trained_result = {
        "counts": raw.tolist(),
        "effects": point.tolist(),
        "writers": n,
        "writerDraws": distributions(draws),
    }
    lane.write(OUT / "trained.json", trained_result)
    # Fixed null inputs: one speaker flag per speaker, edited fifths retain all ties.
    edits = data["speakerEdits"]
    valid = edits >= 0
    bounds = np.quantile(edits[valid], [0.2, 0.4, 0.6, 0.8])
    strata = np.where(valid, np.searchsorted(bounds, edits, side="left"), -1)
    ever = np.zeros(len(edits), bool)
    np.logical_or.at(ever, people, flags)
    groups = [np.flatnonzero(strata == s) for s in np.unique(strata)]
    controls = {k: [] for k in ("allSpeakers", "editFifths", "rotated")}
    tape = OUT / "control-counts.jsonl"
    with tape.open("x", encoding="utf8", buffering=1) as stream:
        import json

        for start in range(0, 200, 4):
            guarded()
            directions = np.column_stack(
                [
                    heads(direction[:-1][None, :], "TP79", "rot", i)[0]
                    for i in range(start, start + 4)
                ]
            )
            scores = np.empty((len(x), 4))
            for offset in range(0, len(x), 8192):
                if offset % 65536 == 0:
                    guarded()
                scores[offset : offset + 8192] = (
                    x[offset : offset + 8192].astype(float) @ directions + direction[-1]
                )
            for col, i in enumerate(range(start, start + 4)):
                guarded()
                cells = {}
                for name in ("allSpeakers", "editFifths", "rotated"):
                    if name == "rotated":
                        _, exposure = threshold(scores[:, col], ~data["held"])
                        active = flags
                    else:
                        seed = int.from_bytes(
                            hashlib.sha256(f"TP79:{name}:{i}".encode()).digest()[:8],
                            "big",
                        )
                        rng = np.random.default_rng(seed)
                        if name == "allSpeakers":
                            perm = rng.permutation(ever)
                        else:
                            perm = ever.copy()
                            for group in groups:
                                perm[group] = rng.permutation(ever[group])
                        exposure, active = high, perm[people]
                    cell, diff = measure(exposure, active, f"{name}-{i:03d}")
                    cells[name] = cell.tolist()
                    controls[name].append(diff)
                stream.write(json.dumps({"ordinal": i, "counts": cells}) + "\n")
            lane.write(
                OUT / "progress.json",
                {
                    "at": lane.now(),
                    "completedControlsPerFamily": start + 4,
                    "total": 200,
                },
            )
    result = {k: distributions(v) for k, v in controls.items()}
    lane.write(OUT / "controls.json", result)
    return {
        "Q33": Q33,
        "endpoints": ["returned anger", "answer from addressee"],
        "relations": ["above", "below", "level"],
        "effects": [
            "above",
            "below",
            "level",
            "above-minus-below",
            "above-minus-level",
            "below-minus-level",
        ],
        "exposures": ["other", "high"],
        "countColumns": ["denominator", "positive"],
        "controlsPerFamily": 200,
        "writerDraws": 2000,
        "pairedBuildsAgree": True,
        "editFifthCutpoints": bounds.tolist(),
        "files": {
            k: lane.pin(OUT / k)
            for k in (
                "census.json",
                "trained.json",
                "control-counts.jsonl",
                "controls.json",
            )
        },
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("serve", "work"))
    parser.add_argument("registration")
    args = parser.parse_args()
    path = Path(__file__).resolve().parent
    plan = lane.read(host.bound(host.DAY / (JOB + ".json"), args.registration))
    if (
        path.name != plan["commit"]
        or plan["cutoff"] != host.END
        or plan["source"] != Q33
    ):
        raise ValueError("Unregistered TP79 source or cutoff")
    for name, h in plan["files"].items():
        host.bound(path / name, h)
    try:
        if args.mode == "serve":
            return host.serve(args.registration, out=OUT, job=JOB, script=__file__)
        return host.work(args.registration, out=OUT, job=JOB, calculate=compute)
    except lane.Busy:
        if args.mode == "work" and not OUT.exists():
            return 75
        raise


if __name__ == "__main__":
    sys.exit(main())
