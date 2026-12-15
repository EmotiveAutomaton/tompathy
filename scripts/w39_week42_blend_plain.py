"""Pair the original TP68 discrimination forecasts with a plain held-out classifier."""

import numpy as np
import word_table_lane as lane
from rapid_blend import CH, P, S, TARGETS, auc_draws, estimate, train
from rapid_cpu_dispatch import confirmed
from rapid_gpu import require_pin
from sklearn.metrics import roc_auc_score
from tompathy_engine.eval.readers.affect_data import ed_situations
from w39_week42_chat_audits import controls

PARENT = "14d0f5893ff71b6256f72833af48fab4f4063aa17ef8d144ce921c4740e1563b"


def plain_predictions(x, y, folds, check):
    result = np.full(len(y), np.nan)
    for k in range(5):
        check()
        held = folds == k
        mean, sd = x[~held].mean(0), x[~held].std(0)
        if np.any(sd == 0) or not held.any():
            raise ValueError("Empty fold or plain feature without training variance")
        theta, _ = train((x[~held] - mean) / sd, y[~held].astype(float), check)
        result[held] = ((x[held] - mean) / sd) @ theta[:-1] + theta[-1]
    if not np.isfinite(result).all():
        raise ValueError("Incomplete plain forecast")
    return result


def measure(week, check):
    rapid = week.parent / "rapid-20261127"
    parent = week.parents[1] / "engine/validation/readers-tp68-blend-2026-11.json"
    require_pin(parent, PARENT)
    original = lane.read(parent)
    design = rapid / "TP68-design-a"
    h = confirmed(design)
    if h != original["designReceiptPin"]:
        raise ValueError("Original TP68 design differs")
    meta = lane.read(design / "receipt.json")["result"]
    frame, intake = ed_situations(week.parent / "readers/data/empathetic-dialogues")
    if intake["intakePin"] != meta["source"]["sourceIntake"]:
        raise ValueError("Original ED order differs")
    require_pin(design / "fixed.npz", meta["filePin"])
    with np.load(design / "fixed.npz", allow_pickle=False) as archive:
        labels = archive["wordNames"][archive["label"]]
        folds, owners = archive["fold"], archive["writer"]
        channels = archive["outputs"][:, 19:]
    names, encoded = np.unique(frame.writer.to_numpy(str), return_inverse=True)
    if not np.array_equal(encoded, owners) or not np.array_equal(labels, frame.label.to_numpy(str)):
        raise ValueError("Original writer or label order differs")
    if any(len(set(folds[owners == j])) != 1 for j in range(len(names))):
        raise ValueError("A writer appears on both sides of an original split")
    x, pins = controls(week, frame)
    manifests = []
    for k in range(5):
        folder = rapid / f"TP68-fold-{k}-a"
        if confirmed(folder) != original["foldReceiptPins"][k]:
            raise ValueError("Original TP68 fitted fold changed")
        manifests.append(lane.read(folder / "receipt.json")["result"]["files"])
    people = len(names)
    weights = np.vstack((np.ones(people), np.random.default_rng(23).multinomial(
        people, np.full(people, 1 / people), size=2000)))
    scores, differences = {}, {}
    for label in TARGETS:
        check()
        y = labels == label
        baseline = auc_draws(y, plain_predictions(x, y, folds, check), owners, weights, check)
        cells = {"plain": estimate(baseline, .5)}
        for kind in (("vector", "outputs", "blend") if label == "embarrassed" else ("vector", "outputs")):
            forecast = np.full(len(y), np.nan)
            file = kind + "-" + label + ".npz"
            for k, hashes in enumerate(manifests):
                path = rapid / f"TP68-fold-{k}-a" / file
                require_pin(path, hashes[file])
                with np.load(path, allow_pickle=False) as a:
                    if not np.array_equal(a["index"], np.flatnonzero(folds == k)):
                        raise ValueError("Saved held-out forecast order differs")
                    forecast[a["index"]] = a["forecast"]
            draws = auc_draws(y, forecast, owners, weights, check)
            old = (original["dedicatedVsFittedPair"]["fittedPairAUC"] if kind == "blend"
                   else original["wordYardstick"][label][kind + "AUC"])
            if not np.allclose([draws[0], *np.quantile(draws[1:], [.025,.975])],
                               [old["value"], *old["interval"]], atol=1e-10, rtol=0):
                raise ValueError("Original AUC or its writer interval differs")
            cells[kind] = {"originalAUC": old["value"], "minusPlain": estimate(draws - baseline)}
        if label == "embarrassed":
            pair = {}
            for a in range(len(CH)):
                for b in range(a + 1, len(CH)):
                    key = CH[a] + " + " + CH[b]
                    value = roc_auc_score(y, channels[:, a] + channels[:, b])
                    if abs(value - original["unfittedBlend"]["pairs"][key]["value"]) > 1e-10:
                        raise ValueError("Unfitted pair rank reproduction differs")
                    pair[key] = float(value - baseline[0])
            selected = tuple(sorted((P, S)))
            differences = {"minusPlainAUC": pair, "pairRank": 1 + sum(
                v > pair[CH[selected[0]] + " + " + CH[selected[1]]] for v in pair.values())}
        scores[label] = cells
    return {"parentPin": PARENT, "readerPins": pins, "reports": len(labels), "writers": people,
            "pairedAUC": scores, "unfitted": differences, "originalYardstick": original["leadOverCovered"],
            "limit": "This compares answer discrimination for the assigned feeling word. The common plain comparison cannot change the ordering of the 45 pairs. No new trajectory or calibrated rank-correlation verdict is estimated."}
