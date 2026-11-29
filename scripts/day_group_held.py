"""TP87 topic-held author inputs and paired orientation blocks on the TP70 design."""

import hashlib
from pathlib import Path

import numpy as np
from day_topic_inputs import RETURN
from rapid_blind_groups import residualize, score_set
from rapid_cpu_dispatch import confirmed
from rapid_group_return import DESIGN
from rapid_head_check import HEAD, bound, read
from rapid_nulls import heads
from rapid_worry_repeat import PREP, ROSTER, WEEK, vector_return
from week_people import rows
from word_table_lane import pin, write

DAY = Path(".local/day-20261128")
JOINS = "84894f9adaa02ad4b51c6078573c6633d8d73be85e91965b5e1644ee646fbb54"


def checked_halves(parts, folds, counts):
    if set(np.unique(folds)) != {0, 1} or len(parts) != 2:
        raise ValueError("Both topic folds are required")
    combined = np.zeros((len(counts), 384))
    for side, (means, used) in enumerate(parts):
        expected = np.where(folds == side, counts, 0)
        if (
            not np.array_equal(used, expected)
            or means.shape != combined.shape
            or not np.isfinite(means).all()
            or np.any(means[used == 0] != 0)
        ):
            raise ValueError("Held topic fold or author order differs")
        combined += means
    return combined[counts > 0]


def prepare(out, check):
    from day_topic_inputs import DAY as topic_dir
    from rapid_cpu_dispatch import ROOT as previous
    from scipy.linalg import lstsq

    orig, source = vector_return()
    transfer = read(topic_dir / "TP80-spark-transfer.json")
    returned = Path(transfer["mirror"])
    result = read(bound(returned / "receipt.json", RETURN))["result"]
    if not (
        transfer["nativeExited"]
        and transfer["leaseReacquired"]
        and transfer["sourceReceiptPin"] == RETURN
        and result["source"] == PREP
        and result["roster"] == ROSTER
        and result["tagHead"] == HEAD
    ):
        raise ValueError("TP80 source or release differs")
    with np.load(
        bound(orig / "author-index.npz", source["files"]["author-index.npz"])
    ) as f:
        people, counts = f["authors"].astype(str), f["all"]
    idx = {a: i for i, a in enumerate(people)}
    if len(idx) != len(people) or (np.count_nonzero(counts), counts.sum()) != (
        5426,
        372842,
    ):
        raise ValueError("Unexpected authors or opening census")
    counts_seen = np.zeros_like(counts)
    lengths = np.zeros_like(counts)
    local = WEEK / "Q20-inputs-a"
    jf = read(bound(local / "receipt.json", JOINS))["joinsPin"]
    for i, row in enumerate(rows(bound(local / "local-joins.jsonl.gz", jf))):
        if i % 5000 == 0:
            check()
        if row["qualifies"] and row["opening"]:
            n = row["words"] - row["suffixWords"]
            if not 1 <= n <= 150:
                raise ValueError("Unexpected registered opening length")
            a = idx[row["author"]]
            counts_seen[a] += 1
            lengths[a] += n
    if not np.array_equal(counts_seen, counts):
        raise ValueError("Opening census differs from TP70")
    use = counts > 0
    length = lengths[use] / counts[use]
    old = previous / "TP70-design-a"
    if confirmed(old) != DESIGN:
        raise ValueError("TP70 design source differs")
    with np.load(bound(orig / "mean-all.npz", source["files"]["mean-all.npz"])) as f:
        raw = residualize(f["x"][use], length)
    with np.load(
        bound(
            old / "blog.npz", read(old / "receipt.json")["result"]["files"]["blog.npz"]
        )
    ) as f:
        if not np.allclose(raw, f["x"], atol=1e-11, rtol=0):
            raise ValueError("Original TP70 length adjustment did not reproduce")
    parts = []
    for side in (0, 1):
        check()
        name = f"k100-held-{side}.npz"
        sha = result["files"][name]
        if transfer["files"]["export/" + name] != sha:
            raise ValueError("Held-out file differs from transfer")
        with np.load(bound(returned / "export" / name, sha), allow_pickle=False) as f:
            parts.append((f["all"], f["allCount"]))
    folds = np.array(
        [hashlib.sha256(("TP80:fold:" + a).encode()).digest()[0] % 2 for a in people]
    )
    held = checked_halves(parts, folds, counts)
    x = residualize(held, length)
    regressors = np.column_stack((np.ones(len(length)), length))
    alt = held - regressors @ lstsq(regressors, held)[0]
    if not np.allclose(x, alt, atol=1e-11, rtol=0):
        raise ValueError("Independent topic-held residuals differ")
    dest = out / "held-author-means.npz"
    split = np.array(
        [
            hashlib.sha256(("TP87:fold:" + a).encode()).digest()[0] % 2
            for a in people[use]
        ]
    )
    with dest.open("xb") as f:
        np.savez_compressed(f, x=x, half=split)
    src = {
        "topicReceipt": RETURN,
        "originalMeans": PREP,
        "roster": ROSTER,
        "originalDesign": DESIGN,
        "openingMetadata": jf,
        "k": 100,
        "authors": len(x),
        "occurrences": int(counts.sum()),
        "privateMeansPin": pin(dest),
        "tagHead": HEAD,
    }
    return src


def bank(out, check, recovery=None):
    import time

    from day_group_held_check import control, independent

    seed = int.from_bytes(hashlib.sha256(b"TP70:resamples:blog").digest()[:8], "big")
    folder = DAY / "TP87-held-inputs-a"
    receipt = confirmed(folder)
    src = read(folder / "receipt.json")["source"]
    with np.load(bound(folder / "held-author-means.npz", src["privateMeansPin"])) as f:
        x = f["x"]
    with np.load(bound(WEEK / "TP58-candidate-b/payload/models/tags.npz", HEAD)) as f:
        w = f["weights"].astype(float)
    n = len(x)
    if (n, src["k"], src["originalDesign"]) != (5426, 100, DESIGN):
        raise ValueError("Wrong topic-held author cohort")
    draws = np.vstack(
        (
            np.ones(n, dtype=int),
            np.random.default_rng(seed).multinomial(n, np.full(n, 1 / n), size=100),
        )
    )
    source = {
        "inputs": receipt,
        **src,
        "rotations": 1000,
        "isotropic": 1000,
        "authorResamples": 100,
        "controlSeedCard": "TP87",
    }
    saved = {}
    if recovery is not None:
        from day_held_recovery import registrations, restore_pair

        original = DAY / "TP87-held-controls-a"
        actual = registrations(DAY, "TP87-held-controls")
        if any(recovery[k] != v for k, v in actual.items()) or source != read(
            original / "bound-inputs.json"
        ):
            raise ValueError("TP87 continuation or bound inputs differ")
        saved = recovery["prefixFiles"]
        source["preservation"] = {
            "originalPlan": recovery["originalPlan"],
            "sourceFailure": recovery["metadata"]["failed.json"],
            "savedPairs": len(saved) // 2,
        }
    write(out / "bound-inputs.json", source)
    starts = time.monotonic()
    manifest = {}
    for family, j in [
        ("trained", 0),
        *((k, j) for j in range(1000) for k in ("rot", "iso")),
    ]:
        check()
        names = [f"{label}-{family}-{j:04d}.npz" for label in "ab"]
        if names[0] in saved:
            restore_pair(original, out, names, saved, family == "trained")
            manifest.update({name: saved[name] for name in names})
            continue
        direction = w if family == "trained" else heads(w, "TP87", family, j)
        other = w if family == "trained" else control(w, family, j)
        if not np.allclose(direction, other, atol=1e-12, rtol=0):
            raise ValueError("Independent TP87 direction generation disagrees")
        a, corr = score_set(x, np.arange(n), direction, draws, check)
        file = out / f"a-{family}-{j:04d}.npz"
        with file.open("xb") as f:
            np.savez_compressed(
                f, stats=a, **({"corr": corr} if family == "trained" else {})
            )
        b, bcorr = independent(x, other, draws, check)
        second = out / f"b-{family}-{j:04d}.npz"
        with second.open("xb") as f:
            np.savez_compressed(
                f, stats=b, **({"corr": bcorr} if family == "trained" else {})
            )
        if not np.allclose(a, b, atol=0.001, rtol=0) or not np.allclose(
            corr, bcorr, atol=0.001, rtol=0
        ):
            raise ValueError("Held grouping calculations disagree; both sets preserved")
        manifest[file.name] = pin(file)
        manifest[second.name] = pin(second)
        write(
            out / "progress.json",
            {
                "pairedSets": len(manifest) // 2,
                "total": 2001,
                "lastFamily": family,
                "lastIndex": j,
                "elapsedSeconds": time.monotonic() - starts,
            },
        )
    write(out / "orientation-manifest.json", manifest)
    counts = {"pairedSets": len(manifest) // 2, "authors": n, "draws": 100}
    for name in ("a", "b"):
        write(out / f"build-{name}.json", counts)
    source["orientationManifest"] = pin(out / "orientation-manifest.json")
    write(out / "input.json", source)
    return source, [counts, counts]


def stage(out, check):
    src = prepare(out, check)
    write(out / "input.json", src)
    summary = {k: src[k] for k in ("authors", "occurrences", "k")}
    for name in ("a", "b"):
        write(out / f"build-{name}.json", summary)
    return src, [summary, summary]
