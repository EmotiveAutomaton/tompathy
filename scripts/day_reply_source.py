"""Verify Q33 and build private ordinal inputs in place. No raw message is opened."""

import hashlib

import numpy as np
from day_topic_spark import DAY, ROOT, bound
from word_table_lane import read

Q33 = "3f969483be34421e9ce2a0a03f9daf48dfb5e855a958bcce47c03fa936b026c4"
REG = "58f69857fbdc607a3bff1a73991d89343476c0cdecd46ba74ce6321781a768fa"
SIZE = 391294


def source(check):
    area = DAY / "archive-b/jobs/Q33"
    rec = read(bound(area / "receipt.json", Q33))
    release = read(area / "released.json")
    if (
        rec["status"] != "complete"
        or release["owner"] != rec["owner"]
        or release["exitCode"]
        or not all(
            release[k] for k in ("nativeExited", "childWaited", "sharedLeaseReacquired")
        )
        or rec["owner"]["registration"] != REG
        or rec["owner"]["job"] != "Q33"
        or read(area / "complete.json") != {"sourceReceiptPin": Q33}
    ):
        raise ValueError("Unverified Q33 terminal")
    cfg = read(bound(DAY / "archive-b/spark.json", REG))
    old = ROOT / "week-20261122"
    week = read(bound(old / "registration.json", cfg["weekRegistration"]))
    head = week["models"]["channels.npz"]
    with np.load(bound(old / "models/channels.npz", head), allow_pickle=False) as f:
        if not np.array_equal(f["active"], np.arange(9)) or f["parameters"].shape != (
            385,
            9,
        ):
            raise ValueError("Different channel order or head")
        direction = f["parameters"][:, 5].astype(float)
    matrix = np.empty((SIZE, 384), np.float32)
    logit = np.empty(SIZE)
    admin, blank = np.zeros(SIZE, bool), np.zeros(SIZE, bool)
    ids, parents, speakers, conversations, edits = [], [], [], [], []
    ordered = hashlib.sha256()
    max_gap = 0.0
    for i in range(0, SIZE, 100):
        if i % 1000 == 0:
            check()
        end = min(SIZE, i + 100)
        name = f"frozen/from-{i:06d}.npz"
        with np.load(
            bound(area / name, rec["artifacts"][name]), allow_pickle=False
        ) as f:
            x = f["x"]
            if (
                x.dtype != np.float32
                or x.shape != (end - i, 384)
                or not np.isfinite(x).all()
            ):
                raise ValueError("Invalid Q33 vector")
            matrix[i:end] = x
            z = x.astype(float) @ direction[:-1] + direction[-1]
            y = f["ten"][:, 5]
            if not np.isfinite(y).all() or np.any((y <= 0) | (y >= 1)):
                raise ValueError(
                    "RAGE linear score cannot be recovered from original probabilities"
                )
            max_gap = max(max_gap, float(np.max(abs(1 / (1 + np.exp(-z)) - y))))
            logit[i:end] = np.log(y) - np.log1p(-y)
            admin[i:end], blank[i:end] = f["admin"], f["blank"]
            keys = f["id"].tolist()
            for k in keys:
                ordered.update(bytes.fromhex(k))
            ids.extend(keys)
            parents.extend(f["reply"].tolist())
            speakers.extend(f["speaker"].tolist())
            conversations.extend(f["conversation"].tolist())
            edits.extend(f["edits"].tolist())
    if max_gap > 1e-5:
        raise ValueError(
            "Original RAGE scores exceed the registered reproduction tolerance"
        )
    orig = rec["result"]["frozen"]
    if (
        len(set(ids)) != SIZE
        or ordered.hexdigest() != orig["orderedPin"]
        or blank.sum() != 6578
    ):
        raise ValueError("Message roster changed")
    index = {ident: i for i, ident in enumerate(ids)}
    parent = np.asarray([index[p] if p else -1 for p in parents])
    people, person = np.unique(speakers, return_inverse=True)
    keys, conv = np.unique(conversations, return_inverse=True)
    if len(people) != 38462 or len(keys) != 125292:
        raise ValueError("Speaker or conversation census differs")
    order = sorted(
        range(len(keys)),
        key=lambda i: hashlib.sha256(("TP79:23:" + keys[i]).encode()).digest(),
    )
    train_conv = np.zeros(len(keys), bool)
    train_conv[order[: len(keys) // 2]] = True
    edits = np.asarray(edits)
    low = np.full(len(people), np.iinfo(np.int64).max)
    high = np.full(len(people), np.iinfo(np.int64).min)
    np.minimum.at(low, person, edits)
    np.maximum.at(high, person, edits)
    if not np.array_equal(low, high):
        raise ValueError("Speaker edit count is inconsistent")
    return (
        {
            "parent": parent,
            "person": person,
            "conv": conv,
            "blank": blank,
            "admin": admin,
            "held": ~train_conv[conv],
            "edits": edits,
            "speakerEdits": low,
        },
        matrix,
        direction,
        logit,
        {
            "q33": Q33,
            "head": head,
            "largestSigmoidGap": max_gap,
            "orderedMessages": ordered.hexdigest(),
            "calibrationConversations": int(train_conv.sum()),
            "heldConversations": int((~train_conv).sum()),
        },
    )
