"""TP81 family count uncertainty on the original saved whole-writer selections."""

import numpy as np
from day_ceiling_a import components, moments, totals


def weighted_counts(data, check):
    """Use sampling multiplicities for both the panel and item agreement."""
    person = data["person"]
    group = data["feeling"]
    vector = np.column_stack((data["x"] @ data["w"].T, data["worry"]))
    residual = vector - (totals(vector, group) / np.bincount(group)[:, None])[group]
    variance = moments(residual, person)
    a, b = data["pairs"].transpose(2, 0, 1)
    ok = np.isfinite(a) & np.isfinite(b)
    a = np.where(ok, a, 0.0)
    b = np.where(ok, 8 - b, 0.0)
    terms = np.column_stack((ok, a, b, a * b, a**2, b**2))
    result = []
    for i, sampled in enumerate(selections(data)):
        if i % 50 == 0:
            check()
        counts = np.bincount(sampled, minlength=len(a))
        n, sa, sb, product, aa, bb = np.split(counts @ terms, 6)
        corr = (product - sa * sb / n) / np.sqrt((aa - sa**2 / n) * (bb - sb**2 / n))
        r = np.maximum(corr, 0)
        reliability = components(variance, counts)[1]
        if not np.isfinite(r).all() or not np.isfinite(reliability).all():
            raise ValueError("Undefined sampled reliability")
        result.append(
            int(np.sum(np.sqrt(reliability[:, None] * (2 * r / (1 + r))) < 0.2))
        )
    return result


def direct_counts(data, check, save=None):
    """Directly select complete writer records and recalculate each trait pair."""
    writer = data["person"]
    n = np.bincount(writer)
    scores = np.column_stack((data["x"] @ data["w"].T, data["worry"]))
    for f in np.unique(data["feeling"]):
        take = data["feeling"] == f
        scores[take] -= scores[take].mean(axis=0)
    means = np.array([scores[writer == p].mean(0) for p in range(len(n))])
    squares = (scores - means[writer]) ** 2
    within = np.array([squares[writer == p].sum(0) for p in range(len(n))])
    result = []
    for i, sample in enumerate(selections(data)):
        if i % 50 == 0:
            check()
        sizes = n[sample]
        m = means[sample]
        average = np.average(m, axis=0, weights=sizes)
        between = np.sum(sizes[:, None] * (m - average) ** 2, axis=0) / (len(sizes) - 1)
        noise = within[sample].sum(0) / (sizes.sum() - len(sizes))
        effective = (sizes.sum() - sizes @ sizes / sizes.sum()) / (len(sizes) - 1)
        signal = np.maximum((between - noise) / effective, 0)
        reliable = signal / (signal + noise * np.mean(1 / sizes))
        count = 0
        for pairs in data["pairs"][sample].transpose(1, 0, 2):
            pairs = pairs[np.isfinite(pairs).all(axis=1)]
            correlation = np.corrcoef(pairs[:, 0], 8 - pairs[:, 1])[0, 1]
            if not np.isfinite(correlation) or not np.isfinite(reliable).all():
                raise ValueError("Undefined direct calculation")
            item = 2 * correlation / (1 + correlation) if correlation > 0 else 0
            count += int(np.count_nonzero(np.sqrt(item * reliable) < 0.2))
        result.append(count)
        if save and (len(result) % 50 == 0 or i == len(data["draws"])):
            start = ((len(result) - 1) // 50) * 50
            save(start, result[start:])
    return result


def selections(data):
    yield np.arange(len(data["pairs"]))
    yield from data["draws"]


def summarize(counts):
    from rapid_blend import estimate

    values = np.asarray(counts)
    return {
        key: estimate(values, bar) for key, bar in (("thread", 73), ("analyst", 100))
    }


def run(out, check, preserved=None):
    from day_cpu import DAY
    from rapid_cpu_dispatch import confirmed
    from word_table_lane import pin, read, write

    prior = DAY / "TP81-a"
    receipt_pin = confirmed(prior)
    published = read(
        DAY.parents[1] / "engine/validation/readers-tp81-ceilings-2026-11.json"
    )
    original = read(prior / "receipt.json")
    path = prior / "TP81-inputs.npz"
    if (
        published["sourceReceiptPin"] != receipt_pin
        or pin(path) != original["source"]["pin"]
    ):
        raise ValueError("Public result or fixed private inputs changed")
    source = {"sourceReceiptPin": receipt_pin, "inputPin": original["source"]["pin"]}
    if preserved:
        import shutil

        previous = DAY / "TP81-family-a"
        for name, expected in preserved.items():
            if pin(previous / name) != expected:
                raise ValueError("Stopped attempt changed: " + name)
        if read(previous / "input.json") != source:
            raise ValueError("Previous draw roster differs")
        proof = read(previous / "exit-verification.json")
        if not all(
            proof.get(k) is True
            for k in (
                "nativeExited",
                "releaseMatches",
                "sharedLeaseAbsent",
                "localLeaseAbsent",
            )
        ):
            raise ValueError("Missing stopped-attempt release")
        for name in ("counts-a.json", "build-a.json"):
            shutil.copyfile(previous / name, out / name)
            if pin(out / name) != preserved[name]:
                raise ValueError("Retained build A differs")
        source["preserved"] = preserved
    write(out / "input.json", source)
    with np.load(path, allow_pickle=False) as saved:
        data = {
            key: saved[key]
            for key in ("x", "w", "person", "feeling", "pairs", "worry", "draws")
        }
    results = []
    for label, calculate in (("a", weighted_counts), ("b", direct_counts)):
        if preserved and label == "a":
            results.append(read(out / "build-a.json"))
            continue
        if preserved:
            (out / "counts-b-parts").mkdir()
            counts = direct_counts(
                data,
                check,
                lambda start, part: write(
                    out / "counts-b-parts" / f"{start:05d}.json", part
                ),
            )
        else:
            counts = calculate(data, check)
        if (
            len(counts) != 2001
            or counts[0] != published["tables"]["grids"]["items"]["belowPointTwo"]
        ):
            raise ValueError("Resamples or original count differ")
        write(out / ("counts-" + label + ".json"), counts)
        tables = summarize(counts)
        write(out / ("build-" + label + ".json"), tables)
        results.append(tables)
    if read(out / "counts-a.json") != read(out / "counts-b.json"):
        raise ValueError("Independent count distributions disagree")
    return source, results
