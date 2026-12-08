"""TP137. All identifiable direct replies with award outcomes verified by the original parent chains."""

from bisect import bisect_left
from collections import defaultdict

import numpy as np
import word_table_lane as lane
from w39_leg40_awards import source_table
from w39_leg40_vectors import save_batch


def intake(week, check):
    original = lane.read(week / "cards/TP127-prior/result.json")
    if not original["qualified"]:
        raise ValueError("Award attribution not qualified")
    receipt, direct, history, awards, _other, unknown, counts, comments = source_table(
        week, check, "TP127-prior"
    )
    threads = defaultdict(list)
    for key, (thread, parent, _, ts) in comments.items():
        if parent == thread:
            threads[thread].append((ts, key))
    if (
        sum(map(len, threads.values())) != 53628
        or counts["datedDistinctAwards"] != 5897
        or len(history) != 3055
    ):
        raise ValueError("Direct-reply source differs from TP127")
    rows = []
    for thread, items in sorted(direct.items()):
        check()
        all_replies = threads[thread]
        ranks = {
            key: i + 1
            for i, (_, key) in enumerate(
                sorted((time, k) for time, k in all_replies if time is not None)
            )
        }
        for ts, key, writer, _, text in items:
            if (
                writer in unknown
                or not isinstance(text, str)
                or text.strip().lower() in ("", "[deleted]", "[removed]")
            ):
                continue
            rows.append(
                (
                    ts,
                    key,
                    writer,
                    thread,
                    ranks[key],
                    len(all_replies),
                    len(text.split()),
                    key in awards,
                    bisect_left(history.get(writer, []), ts),
                )
            )
    rows.sort()
    authors = {k: i for i, k in enumerate(sorted({r[2] for r in rows}))}
    groups = {k: i for i, k in enumerate(sorted({r[3] for r in rows}))}
    arrays = {
        "author": np.array([authors[r[2]] for r in rows]),
        "thread": np.array([groups[r[3]] for r in rows]),
        "order": np.arange(len(rows)),
        "rank": np.array([r[4] for r in rows]),
        "thread_size": np.array([r[5] for r in rows]),
        "words": np.array([r[6] for r in rows]),
        "award": np.array([r[7] for r in rows]),
        "prior": np.array([r[8] for r in rows]),
    }
    dest = week / "cards/TP137-intake/rows.npz"
    save_batch(dest, **arrays)
    return {
        "directReplies": 53628,
        "sourceThreads": lane.read(receipt)["threads"],
        "eligible": len(rows),
        "excluded": 53628 - len(rows),
        "authors": len(authors),
        "threads": len(groups),
        "eligibleAwards": sum(r[7] for r in rows),
        "datedAwards": len([t for dates in history.values() for t in dates]),
        "recipients": len(history),
        "privateTablePin": lane.pin(dest),
        "previousReceiptPin": lane.pin(week / "cards/TP127-prior/result.json"),
        "rankRule": "All dated direct replies by time and release ID. Thread size is the full direct-reply count.",
        "limit": "Attributed OP awards and dated replies visible inside this release only.",
    }


def size_shuffles(week, check):
    from pathlib import Path

    import op_awards as op
    from rapid_gpu import require_pin

    folder = week / "cards"
    src = folder / "TP137-size/result.json"
    parent = lane.read(src)
    require_pin(folder / "TP137-history/result.json", parent["sourceReceiptPin"])
    history = lane.read(folder / "TP137-history/result.json")
    require_pin(Path(op.__file__), parent["operatorPin"])
    test = lane.read(week / "week41/selftests/awards.json")
    if (
        not test["passed"]
        or test["sha256"] != parent["operatorPin"]
        or parent["shuffles"] != {"n": 200, "met": 10}
    ):
        raise ValueError("The original thread-size shuffle control differs")
    rows = folder / "TP137-intake/rows.npz"
    require_pin(rows, history["sourcePin"])
    with np.load(rows, allow_pickle=False) as z:
        a = {
            k: z[k]
            for k in (
                "award",
                "rank",
                "words",
                "order",
                "thread_size",
                "thread",
                "author",
            )
        }
    if (
        any(not np.isfinite(col).all() for col in a.values())
        or (
            (a["rank"] < 1)
            | (a["thread_size"] < 1)
            | (a["author"] == -1)
            | (a["thread"] == -1)
        ).any()
    ):
        raise ValueError("The registered complete forum roster differs")
    idx, gid, starts = op._sort_author(a["author"], a["order"])
    y = (a["award"][idx] > 0).astype(float)
    sz = a["thread_size"][idx]
    ls = np.log(sz)
    design = op._design(
        gid,
        starts,
        y,
        np.zeros(len(y)),
        np.log(a["rank"][idx]),
        np.log(np.maximum(a["words"][idx], 1)),
        ls,
        ls - ls.mean(),
    )
    _, tix = np.unique(a["thread"][idx], return_inverse=True)
    sizes = np.zeros(tix.max() + 1)
    sizes[tix] = sz
    median = np.median(sizes)
    if not np.array_equal(sizes[tix], sz) or median != parent["table"]["size_median"]:
        raise ValueError("Thread-size strata differ")
    weights = op._boot_counts(np.random.default_rng(41), len(starts), 200)
    original = op._size_core(design, y, gid, len(starts), sz > median, weights)[
        "size_difference"
    ]
    if not np.isclose(original, parent["table"]["size_difference"], rtol=0, atol=1e-12):
        raise ValueError("The original size difference does not reproduce")
    rng = np.random.default_rng([41, 1])
    for _ in range(200):
        rng.permutation(len(sizes))
    passed = 0
    run = folder / "TP137-size-continued-shuffles"
    parent_pin = lane.pin(src)
    for i in range(200, 400):
        check()
        perm = sizes[rng.permutation(len(sizes))][tix]
        file = run / f"draw-{i}.json"
        if not file.exists():
            x = design.copy()
            x[:, 7] = np.log(perm)
            lo = op._size_core(x, y, gid, len(starts), perm > median, weights)["sd_lo"]
            lane.write(
                file,
                {
                    "index": i,
                    "parentPin": parent_pin,
                    "met": bool(lo is not None and lo > 0),
                },
            )
        result = lane.read(file)
        if result["parentPin"] != parent_pin or result["index"] != i:
            raise ValueError("Different forum shuffle checkpoint")
        passed += int(result["met"])
    return {
        "parentPin": parent_pin,
        "sourcePin": history["sourcePin"],
        "operatorPin": parent["operatorPin"],
        "people": len(starts),
        "texts": len(y),
        "original": 10,
        "second": passed,
        "combined": 10 + passed,
        "combinedDraws": 400,
        "estimate": original,
        "interval": [parent["table"]["sd_lo"], parent["table"]["sd_hi"]],
        "limit": "Thread sizes are shuffled across threads. The observed comparison and its original interval remain fixed.",
    }


def measure(week, name, check):
    from pathlib import Path

    import op_awards as op

    if name == "TP137-intake":
        return intake(week, check)
    if name == "TP137-size-continued-shuffles":
        return size_shuffles(week, check)
    if name == "TP137-size":
        source = week / "cards/TP137-history/result.json"
        previous = lane.read(source)
        result = previous["result"]
        if result["kind"] != "history" or result["B"] != 2000 or result["m"] != 0.024:
            raise ValueError("Size contrast is not bound to the registered history fit")
        fields = (
            "pmf_small",
            "pmf_small_lo",
            "pmf_small_hi",
            "pmf_large",
            "pmf_large_lo",
            "pmf_large_hi",
            "size_difference",
            "sd_lo",
            "sd_hi",
            "size_median",
        )
        return {
            "sourceReceiptPin": lane.pin(source),
            "operatorPin": previous["operatorPin"],
            "counts": result["counts"],
            "table": {k: result[k] for k in fields},
            "shuffles": result["shuffles"]["standing_needs_size"],
            "registeredHistoryRule": op.verdict(result, "standing_needs_size", m=0.024),
            "sizeSpecificSensitivity": op.verdict(
                result, "standing_needs_size", m=0.451
            ),
            "limit": "A practice trend can produce a size contrast. The same fitted contrast is read at both documented margins.",
        }
    receipt = lane.read(week / "cards/TP137-intake/result.json")
    file = week / "cards/TP137-intake/rows.npz"
    if lane.pin(file) != receipt["privateTablePin"]:
        raise ValueError("TP137 direct reply table changed")
    test = lane.read(week / "week41/selftests/awards.json")
    if not test["passed"] or lane.pin(Path(op.__file__)) != test["sha256"]:
        raise ValueError("Unverified award operator")
    with np.load(file, allow_pickle=False) as f:
        a = {k: f[k] for k in f}
    check()
    if name == "TP137-gaps":
        result = op.gaps(
            a["author"], a["order"], a["award"], words=a["words"], m=0.177, seed=41
        )
        kinds = ("sooner_after_first", "jump_not_practice")
    elif name == "TP137-history":
        fields = ("award", "order", "rank", "words", "thread_size", "author", "thread")
        result = op.history(*(a[k] for k in fields), m=0.024, seed=41)
        kinds = ("standing_helps", "standing_needs_size")
    else:
        raise ValueError("Unknown award unit")
    check()
    return {
        "operatorPin": test["sha256"],
        "sourcePin": receipt["privateTablePin"],
        "people": receipt["authors"],
        "counts": result.get("counts", {}),
        "result": result,
        "operatorVerdicts": {k: op.verdict(result, k) for k in kinds},
    }
