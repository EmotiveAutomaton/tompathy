"""Cohen's kappa and whole-writer uncertainty on jointly valid registered reports."""

import numpy as np
from tompathy_engine.eval.readers.person_halves import resamples, summary


def calculate(a, b, writer, size, check):
    people, idx = np.unique(writer, return_inverse=True)
    cells = np.zeros((len(people), size * size))
    np.add.at(cells, (idx, a * size + b), 1)

    def row(w):
        table = (w @ cells).reshape(-1, size, size)
        total = table.sum((1, 2))
        correct = np.trace(table, axis1=1, axis2=2)
        chance = np.sum(table.sum(1) * table.sum(2), axis=1) / total
        return np.divide(
            correct - chance,
            total - chance,
            out=np.full(len(total), np.nan),
            where=total != chance,
        )

    observed = row(np.ones((1, len(people))))[0]
    sample = []
    for batch in np.array_split(resamples(len(people)), 40):
        check()
        sample.extend(row(batch))
    return {
        "n": len(a),
        "writers": len(people),
        "confusion": cells.sum(0).reshape(size, size).astype(int).tolist(),
        "kappa": summary(observed, np.array(sample)),
        "tier": "unavailable"
        if not np.isfinite(observed)
        else "usable"
        if observed >= 0.6
        else "descriptive"
        if observed >= 0.4
        else "unused",
    }


def run(out, check):
    from day_need_agreement_check import verify
    from day_need_pairs import prepare
    from word_table_lane import write

    source = prepare(out, check)
    write(out / "input.json", source)
    results = []
    with np.load(out / "need-marks.npz", allow_pickle=False) as arr:
        for tag, fn in (("a", calculate), ("b", verify)):
            tables = {}
            for name in ("ed", "envent", "combined"):
                names = ("ed", "envent") if name == "combined" else (name,)

                def column(k, names=names):
                    return np.concatenate([arr[p + k] for p in names])

                writers = column("Writer")
                pairs = {}
                for l, r in (
                    ("B", "C"),
                    ("B", "need2"),
                    ("B", "need3"),
                    ("need2", "need3"),
                ):
                    left, right = column(l), column(r)
                    sel = column(l + "Selected") & column(r + "Selected")
                    valid = sel & (left[:, 0] >= 0) & (right[:, 0] >= 0)
                    pair = {
                        "selected": int(sel.sum()),
                        "leftValid": int((sel & (left[:, 0] >= 0)).sum()),
                        "rightValid": int((sel & (right[:, 0] >= 0)).sum()),
                    }
                    for j, field in enumerate(("need", "change")):
                        pair[field] = fn(
                            left[valid, j].astype(int),
                            right[valid, j].astype(int),
                            writers[valid],
                            len(source[field + "Labels"]),
                            check,
                        )
                    pairs[l + "-" + r] = pair
                tables[name] = pairs
            write(out / f"build-{tag}.json", tables)
            results.append(tables)
    return source, results


def calculate_bw(a, b, writer, size, check):
    row = calculate(a, b, writer, size, check)
    cells = np.asarray(row["confusion"], dtype=np.int64)
    n = int(cells.sum())
    chance = int(cells.sum(0) @ cells.sum(1))
    numerator = n * int(cells.trace()) - chance
    denominator = n * n - chance
    row["tier"] = (
        "unavailable"
        if denominator == 0
        else "usable"
        if 5 * numerator >= 3 * denominator
        else "descriptive"
        if 5 * numerator >= 2 * denominator
        else "unused"
    )
    return row
