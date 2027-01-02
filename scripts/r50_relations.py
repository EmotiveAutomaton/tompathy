"""Frozen, directional NLI on B10 training alternatives only. Never generate text."""

import hashlib
import os
import time

import numpy as np
import word_table_lane as lane
from r46_features import batchwrite
from r49_nli import PairScores
from r50_lock import seed
from r50_training import PAIR_CODE, PAIR_RECEIPT, pair_inputs

CONTROL = "0dc5c2f23ca8cd7e7a0946ae2e51cdad8c65b0339458f346f0cd73b7ba528f51"
INPUT_CODE = "68a839912c454716fe9780637374eca43c6148ddbccd2b7aeda740e141334ee1"
NLI_CODE = "15a99b09bc9641cd2b5c34011385792acd665406a21e70c417a3cee4676b6fca"
NLI_PIN = "790cafffa114454dc9c5e46940f36db746c9610fd81213b5f580e57cc441dff5"
SIZE = 16


def verify_values(values, n):
    if values.shape != (n, 2, 8) or not np.isfinite(values).all():
        raise ValueError("shape or nonfinite classifier output")
    scores = values.reshape(n, 2, 2, 4)
    if np.any((scores < 0) | (scores > 1)):
        raise ValueError("probability range")
    if not np.allclose(scores[:, :, :, :3].sum(axis=3), 1, atol=1e-6, rtol=0):
        raise ValueError("three-class sum")
    if np.any(scores[:, :, :, 0] > scores[:, :, :, 3] + 1e-6):
        raise ValueError("maximum below mean")


def classify(reader, triples):
    from r46_bind import key

    result = np.empty((len(triples), 2, 8))
    for j, (prompt, a, b) in enumerate(triples):
        alternatives = (a, b)
        order = sorted(
            range(2),
            key=lambda i: (
                seed("TP294:NLI:" + key(alternatives[i])),
                key(alternatives[i]),
            ),
        )
        for k in order:
            result[j, k] = reader(prompt, alternatives[k])
    verify_values(result, len(triples))
    return result


def batch(path, keys, reader, triples, check):
    order = np.asarray(keys, dtype="S64")
    if len(keys) != len(triples) or len(set(keys)) != len(keys):
        raise ValueError("batch order")
    if not path.exists():
        values = classify(reader, triples)
        check()
        batchwrite(
            path, pairs=order, relations=values, model=NLI_PIN, source=PAIR_RECEIPT
        )
    with np.load(path, allow_pickle=False) as z:
        if (
            z["model"].item() != NLI_PIN
            or z["source"].item() != PAIR_RECEIPT
            or not np.array_equal(z["pairs"], order)
        ):
            raise ValueError("source, model or order mismatch")
        verify_values(z["relations"], len(keys))
    return lane.pin(path)


def controls_ok(prior, plan):
    return (
        prior["eligible"]
        and prior["tokenization"]
        and not prior["labels"]
        and prior["directionalCheck"] == [0, 1, 2]
        and prior["nli"] == NLI_PIN == plan["nli"]["pin"]
        and plan["scripts"]["r49_nli.py"] == NLI_CODE
        and plan["scripts"]["r50_pairs.py"] == PAIR_CODE
        and plan["scripts"]["r50_training.py"] == INPUT_CODE
    )


def run(root, plan, unit, controls):
    assert unit == "TP294-track2" and plan["component"] == "training-relations"
    assert os.environ["CUDA_VISIBLE_DEVICES"] == "" and plan["lane"] == "cpu"
    controls.check()
    old = root.parents[1] / "r49/dec30a/dec30a-b06"
    f = old / "components/TP286-bind.json"
    assert lane.pin(f) == CONTROL == plan["previousResults"]["dec30a-b06"]["TP286-bind"]
    prior = lane.read(f)
    assert prior["owner"] == lane.read(old / "released.json")["owner"]
    assert prior["plan"] == lane.pin(old / "plan.json")
    assert controls_ok(prior["result"], plan)
    folds, bank, _ = pair_inputs(root, controls.check)
    reader = PairScores(plan["nli"], controls.check)
    folder = root / plan["block"]
    chain = hashlib.sha256()
    started = time.monotonic()
    files = 0
    for j, rows in enumerate(folds):
        dest = folder / f"relations-{j}"
        dest.mkdir(exist_ok=True)
        for i in range(0, len(rows), SIZE):
            controls.check()
            entries = rows[i : i + SIZE]
            triples = [bank[item["row"]] for item in entries]
            keys = [item["pair"] for item in entries]
            pin = batch(dest / f"{i:04d}.npz", keys, reader, triples, controls.check)
            chain.update(pin.encode())
            files += 1
            lane.write(
                folder / "progress.json",
                {
                    "step": "frozen text relations",
                    "done": j * 4800 + i + len(entries),
                    "total": 24000,
                    "files": files,
                    "seconds": time.monotonic() - started,
                },
            )
    assert files == 1500
    return {
        "model": NLI_PIN,
        "source": PAIR_RECEIPT,
        "controls": CONTROL,
        "files": files,
        "pairs": len(bank),
        "answers": 2 * len(bank),
        "directions": 2,
        "chain": chain.hexdigest(),
        "generation": False,
        "fit": False,
        "jointLabels": False,
    }
