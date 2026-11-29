"""Bind the TP82 within-author comparison to saved Q20 and Q21 opening scores."""

import hashlib

import numpy as np
from day_group_channel_inputs import roster, transfer
from day_land_ceilings import verified
from rapid_content import Q21
from rapid_head_check import Q20, bound
from rapid_worry_repeat import ROSTER
from word_table_lane import pin, write


def run(out, check):
    reference, rec, _ = verified("TP87-channel-inputs-confirm")
    lookup, writers, occurrences, counts = roster(check)
    orig, q20, files = transfer("Q20", Q20)
    extra, q21, other = transfer("Q21", Q21)
    tags = np.full((len(lookup), 19), np.nan)
    channels = np.full((len(lookup), 10), np.nan)
    shards = sorted(q20["vectors"])
    if len(shards) != 10027 or len(lookup) != 336040 or len(occurrences) != 372842:
        raise ValueError("Unexpected blog source census")
    for i in range(0, len(shards), 100):
        group = []
        for name in shards[i : i + 100]:
            check()
            key, pkey = "scores-" + name, "blog-pride-" + name
            if files[key] != q20["outputs"][key] or other[pkey] != q21["outputs"][pkey]:
                raise ValueError("Source and transfer manifests differ")
            with np.load(bound(orig / key, files[key]), allow_pickle=False) as a:
                ids = a["ids"].astype(str)
                ix = np.array([j for j, s in enumerate(ids) if s in lookup], dtype=int)
                if not len(ix):
                    continue
                dest = np.array([lookup[s] for s in ids[ix]])
                if len(set(dest)) != len(dest) or np.isfinite(tags[dest]).any():
                    raise ValueError("Duplicate opening score")
                probability = a["tags"][ix]
                nine = a["channels"][ix]
            with np.load(bound(extra / pkey, other[pkey]), allow_pickle=False) as b:
                pride = b["pride"]
                if pride.shape != (len(ids),):
                    raise ValueError("Misaligned PRIDE scores")
                ten = np.column_stack((nine, pride[ix]))
            if not np.all(
                np.isfinite(probability) & (probability > 0) & (probability < 1)
            ) or not np.all(np.isfinite(ten) & (ten >= 0) & (ten <= 1)):
                raise ValueError(
                    "Linear tag scores unavailable from saved probabilities, or invalid channel score"
                )
            tags[dest], channels[dest] = probability, ten
            group.extend(dest)
        dest = np.asarray(group, dtype=int)
        block = out / f"joined-{i:05d}.npz"
        with block.open("xb") as f:
            np.savez_compressed(
                f, positions=dest, tags=tags[dest], channels=channels[dest]
            )
        write(
            out / "progress.json",
            {
                "verifiedShards": min(i + 100, len(shards)),
                "lastBlock": block.name,
                "pin": pin(block),
            },
        )
    if not np.isfinite(tags).all() or not np.isfinite(channels).all():
        raise ValueError("Missing opening scores")
    keep = counts > 0
    reference_file = (
        out.parent / "TP87-channel-inputs-confirm-a/author-channel-means.npz"
    )
    with np.load(
        bound(reference_file, rec["source"]["privateMeansPin"]), allow_pickle=False
    ) as f:
        ch = channels[occurrences]
        means = np.column_stack(
            [
                np.bincount(writers, weights=v, minlength=len(counts))[keep]
                / counts[keep]
                for v in ch.T
            ]
        )
        if not np.array_equal(counts[keep], f["count"]) or not np.allclose(
            means, f["means"], rtol=0, atol=1e-12
        ):
            raise ValueError(
                "Per-author channel means differ from the verified original comparison"
            )
    _, who = np.unique(writers, return_inverse=True)
    seed = int.from_bytes(hashlib.sha256(b"TP82:resamples:blog").digest()[:8], "big")
    draws = np.random.default_rng(seed).integers(
        0, int(keep.sum()), size=(2000, int(keep.sum())), dtype=np.int32
    )
    dest = out / "within-author.npz"
    with dest.open("xb") as f:
        np.savez_compressed(
            f,
            probabilities=tags,
            channel=channels,
            occurrences=occurrences,
            writer=who,
            draws=draws,
        )
    src = {
        "q20": Q20,
        "q21": Q21,
        "roster": ROSTER,
        "originalChannelReceipt": reference,
        "privatePanelPin": pin(dest),
        "authors": int(keep.sum()),
        "occurrences": len(writers),
        "uniqueOpenings": len(lookup),
        "draws": len(draws),
        "channels": rec["source"]["channels"],
    }
    write(out / "input.json", src)
    a = {"authors": len(np.unique(who)), "occurrences": len(who)}
    b = {"authors": int(keep.sum()), "occurrences": int(counts.sum())}
    for k, r in (("a", a), ("b", b)):
        write(out / f"build-{k}.json", r)
    return src, [a, b]
