"""TP105(b) unadjusted component, using the full Q24 feature roster and local date parity."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_anxiety_loss import outside_tags
from w39_leg40 import write
from w39_leg40_blog_features import feature_sources, lines

CHANNELS = ("SADNESS", "FEAR", "RAGE", "PRIDE", "SEEKING")
MASK = "a2383b1e704ffb4beb120bfbf550c3fc111a61ab06cba85185aa5d2e3db93a64"


def observations(groups, sources, half, lookup, features, check):
    good = features.index("pleasantness")
    bad = features.index("unpleasantness")
    selected = []
    offset = valid = 0
    for author, group in enumerate(groups):
        check()
        current = []
        for key, content in group:
            ordinal, ident, value = next(sources)
            if key != ident or (ordinal is not None and ordinal != author):
                raise ValueError("Q24 feature roster or author differs")
            if value is not None:
                if len(value) != len(features) or any(type(v) is not int or not 1 <= v <= 5 for v in value):
                    raise ValueError("Invalid feature vector")
                current.append((author, int(half[offset]), lookup[content], value[good] - value[bad]))
            offset += 1
        valid += len(current)
        if len(current) >= 100:
            selected.extend(current)
    if offset != len(half) or next(sources, None) is not None:
        raise ValueError("Extra parity bits or feature rows")
    return np.asarray(selected, dtype=np.int64).reshape(-1, 4), valid


def frozen_inputs(week, check):
    intake = week / "cards/TP128-blog-intake/result.json"
    require_pin(intake, "124882b591b16e974b7a53606ab5840fd37f3e3d4f7dafbeb8a461057d692f1e")
    parent = lane.read(intake)
    c = parent["counts"]
    file = week / "leg40/inputs/TP105b-workstation-date-parity.lsb"
    require_pin(file, MASK)
    bits = np.unpackbits(np.frombuffer(file.read_bytes(), dtype=np.uint8), bitorder="little")
    if len(bits) != 8 * ((c["rows"] + 7) // 8) or np.any(bits[c["rows"]:]):
        raise ValueError("Parity mask length or padding differs")
    src = week.parent / "rapid-20261127/TP61-vectors-b"
    require_pin(src / "receipt.json", "258d14c8405973cb7db874895a18a46e054241c3638e89d39bf73aef7941f02d")
    pins = lane.read(src / "receipt.json")["localScratch"]
    for filename, key in (("opening-ids.npy", "ids"), ("openings.npy", "vectors")):
        require_pin(src / filename, pins[key])
    keys = np.load(src / "opening-ids.npy", allow_pickle=False)
    matrix = np.load(src / "openings.npy", mmap_mode="r", allow_pickle=False)
    lookup = {key.decode("ascii"): i for i, key in enumerate(keys)}
    if len(lookup) != len(keys) or matrix.shape != (len(keys), 384):
        raise ValueError("Original vector index differs")
    roster, rp, sources, receipts = feature_sources(week)
    if rp != parent["rosterPin"] or receipts != parent["sourceReceipts"]:
        raise ValueError("Earlier study intake differs")
    features = list(lane.core.FEATURES)
    data, valid = observations(lines(roster), sources, bits[:c["rows"]], lookup, features, check)
    people, halves, indices, event = data.T
    if (len(data), valid, len(np.unique(people))) != (c["eligibleRows"], c["valid"], c["eligibleAuthors"]):
        raise ValueError("Eligible blog cohort differs from the verified coverage report")
    carry = week / "copies/carry"
    manifest = lane.read(carry / "manifest.json")
    weights = carry / "ed-mark.npz"
    require_pin(weights, manifest["files"][weights.name])
    labels = manifest["source"]["panels"]["ed"]["channels"]
    with np.load(weights, allow_pickle=False) as f:
        directions = outside_tags(f["channels"], f["tags"])[[labels.index(ch) for ch in CHANNELS]]
    proof = {"intakePin": lane.pin(intake), "parityPin": MASK, "vectorsPin": pins["vectors"], "headSourcePin": lane.pin(weights)}
    return matrix, indices, directions, event, people, halves, proof


def project(matrix, indices, directions, check):
    # Repeated wording retains its occurrence count and its own author's date parity.
    scores = np.empty((len(indices), len(CHANNELS)), dtype=float)
    for start in range(0, len(indices), 4096):
        check()
        chunk = slice(start, start + 4096)
        scores[chunk] = matrix[indices[chunk]] @ directions.T
    sd = scores.std(axis=0)
    if not np.all(np.isfinite(sd) & (sd > 0)):
        raise ValueError("Missing or constant channel scores")
    return (scores - scores.mean(axis=0)) / sd


def measure(week, check):
    import op_person_slopes as op

    matrix, indices, directions, event, people, halves, proof = frozen_inputs(week, check)
    scores = project(matrix, indices, directions, check)
    folder = week / "cards/TP128-blog-plain"
    proof["operatorPin"] = lane.pin(Path(op.__file__))
    tables = {}
    for j, ch in enumerate(CHANNELS):
        check()
        path = folder / "cells" / (ch + ".json")
        if not path.exists():
            r = op.run(scores[:, j], event[:, None], people, halves, B=2000, seed=23)
            aggregate = {"counts": r["counts"], "heldout": r["heldout"]}
            aggregate["dial"] = r["repeat"].get("dial", {})
            aggregate["pooledVerdict"] = op.verdict(r, None, "pooled_slopes_beat_group")
            aggregate["dialVerdict"] = op.verdict(r, "dial", "repeats", bar=.5)
            write(path, {"channel": ch, "proof": proof, "aggregate": aggregate})
        held = lane.read(path)
        if held["proof"] != proof or held["channel"] != ch:
            raise ValueError("Checkpoint belongs to another channel fit")
        tables[ch] = held["aggregate"]
        write(folder / "progress.json", {"channels": len(tables), "total": len(CHANNELS)})
    write(folder / "result.json", dict(card=folder.name, **proof, tables=tables, rows=len(indices),
          authors=len(np.unique(people)), limit="The events are a reader's marks and the feelings are a head's readings of the same words. A repeat shows something of the author persists and does not say it is how she reacts."))
    return 0
