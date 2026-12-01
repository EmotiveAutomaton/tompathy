"""Bind the TP108 conversation roster and retain only numeric inputs in private storage."""

import itertools
import os

import numpy as np
import word_table_lane as lane
from day_archive_jobs import AREA, FILES, WIKI, wiki_rows
from rapid_gpu import require_pin
from w39_frozen import REG

Q33_RECEIPT = "3f969483be34421e9ce2a0a03f9daf48dfb5e855a958bcce47c03fa936b026c4"


def prepare(week, check):
    from week_spark import ROOT

    source = week.parent / "day-20261128/archive-b/jobs/Q33"
    require_pin(source / "receipt.json", Q33_RECEIPT)
    require_pin(AREA / WIKI, FILES[WIKI])
    require_pin(ROOT / "registration.json", REG)
    models = lane.read(ROOT / "registration.json")["models"]
    encoders = [
        {k.split("/", 1)[1]: v for k, v in models.items() if k.startswith(prefix + "/")}
        for prefix in ("base", "need")
    ]
    if not all(encoders):
        raise ValueError("Missing original encoder identities")
    rec = lane.read(source / "receipt.json")
    salt = (week.parent / "day-20261128/archive/Q33-private-salt").read_bytes()
    original = wiki_rows(AREA / WIKI, salt)
    fields = {
        key: []
        for key in ("speaker", "conversation", "admin", "edits", "length", "tags")
    }
    vectors_saved = True
    for filename, digest in sorted(rec["artifacts"].items()):
        if not filename.startswith("frozen/from-") or not filename.endswith(".npz"):
            continue
        check()
        path = source / filename
        require_pin(path, digest)
        with np.load(path, allow_pickle=False) as batch:
            ids = batch["id"]
            current = list(itertools.islice(original, len(ids)))
            if [r["id"] for r in current] != ids.tolist():
                raise ValueError("Original message order differs from Q33")
            for key in ("speaker", "conversation", "admin", "edits"):
                if not np.array_equal(batch[key], [r[key] for r in current]):
                    raise ValueError("Original Q33 metadata differs: " + key)
                fields[key].append(batch[key])
            fields["length"].append(
                np.array([len(r["text"].split()) for r in current], dtype=np.int32)
            )
            tags = batch["tags"]
            if (
                tags.shape != (len(ids), 19)
                or not np.isfinite(tags).all()
                or np.any((tags < 0) | (tags > 1))
            ):
                raise ValueError("Q33 tag layer differs")
            fields["tags"].append(tags)
            vectors_saved &= (
                "needX" in batch or encoders[0] == encoders[1] and "x" in batch
            )
    if next(original, None) is not None:
        raise ValueError("Q33 ended before the archive roster")
    arrays = {k: np.concatenate(v) for k, v in fields.items()}
    if len(arrays["length"]) != 391294:
        raise ValueError("Q33 message count differs")
    counts = {
        "messages": len(arrays["length"]),
        "missingEditCountMessages": int((arrays["edits"] < 0).sum()),
        "emptyMessages": int((arrays["length"] == 0).sum()),
    }
    for key in ("speaker", "conversation"):
        values, arrays[key] = np.unique(arrays[key], return_inverse=True)
        counts[key + "s"] = len(values)
    dest = week / "copies/TP108"
    dest.mkdir(exist_ok=True)
    path = dest / "observed.npz"
    tmp = path.with_suffix(".partial")
    with tmp.open("wb") as f:
        np.savez_compressed(f, **arrays)
    os.replace(tmp, path)
    lane.write(
        dest / "inputs.json",
        {
            "counts": counts,
            "arrayPin": lane.pin(path),
            "sourceReceiptPin": Q33_RECEIPT,
            "sourceArchivePin": FILES[WIKI],
            "completeNeedVectorsSaved": bool(vectors_saved),
            "lengthUnit": "Whitespace-delimited words per original message.",
            "scope": "Bound observed predictors and role metadata. This preparation produces no standing verdict.",
        },
    )
