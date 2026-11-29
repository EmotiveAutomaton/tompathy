"""Bind the original short-text order panel without making new reader calls."""

from itertools import combinations

import numpy as np

NAMES = ("SEEKING", "RAGE", "FEAR", "SADNESS")
PAIRS = tuple(combinations(range(4), 2))
COLUMNS = (*NAMES, *(f"{NAMES[a]} before {NAMES[b]}" for a, b in PAIRS))
PREVIOUS = {
    "RAGE": "rageCentre",
    "FEAR": "fearCentre",
    "SADNESS": "sadnessCentre",
    "RAGE before SADNESS": "sadnessMinusRage",
    "FEAR before SADNESS": "sadnessMinusFear",
}


def prepare(out, check):
    from day_cpu import DAY
    from rapid_cpu_dispatch import ROOT, confirmed
    from rapid_head_check import bound
    from rapid_short_order import WORDS
    from rapid_word_contrasts import draws
    from tompathy_engine.eval.readers.tp30 import CHANNELS
    from word_table_lane import pin, read

    folder = ROOT / "TP65-inputs-a"
    source = confirmed(folder)
    original = DAY.parents[1] / "engine/validation/readers-tp66-short-2026-11.json"
    reference = read(original)
    if reference["inputReceiptPin"] != source:
        raise ValueError("Original short panel source differs")
    meta = read(folder / "receipt.json")["result"]
    filepath = bound(folder / "aligned.npz", meta["files"]["aligned.npz"])
    panels = {}
    with np.load(filepath, allow_pickle=False) as data:
        count, src, word, writer = (
            data[k] for k in ("counts", "source", "word", "writer")
        )
        p, ordinal = data["parents"], data["ordinal"]
        columns = [
            CHANNELS.index(k) for k in ("SEEKING", "RAGE", "FEAR", "PANIC/GRIEF")
        ]
        scores = data["forecasts"][:, columns]
        for name, labels in WORDS.items():
            check()
            ids = np.flatnonzero((src == name) & (count >= 2))
            take = np.isin(p, ids)
            order = np.flatnonzero(take)[np.lexsort((ordinal[take], p[take]))]
            lengths = count[ids].astype(int)
            group = np.repeat(np.arange(len(ids)), lengths)
            offsets = np.r_[0, lengths.cumsum()[:-1]]
            if not np.array_equal(p[order], ids[group]) or not np.array_equal(
                ordinal[order], np.arange(len(group)) - offsets[group]
            ):
                raise ValueError("Original sentence order differs")
            people, who = np.unique(writer[ids], return_inverse=True)
            loss = np.isin(word[ids], labels)
            if not np.isfinite(scores[order]).all():
                raise ValueError("Nonfinite saved sentence score")
            path = out / (name + "-raw.npz")
            with path.open("xb") as f:
                np.savez_compressed(
                    f,
                    length=lengths,
                    who=who,
                    loss=loss,
                    sentence=scores[order],
                    weights=draws(len(people)).astype(np.uint16),
                )
            panels[name] = {
                "pin": pin(path),
                "texts": len(ids),
                "writers": len(people),
                "lossTexts": int(loss.sum()),
                "sentences": len(order),
            }
    return {
        "panels": panels,
        "inputReceiptPin": source,
        "baselinePin": pin(original),
        "TP66ReceiptPin": reference["sourceReceiptPin"],
    }


def summarize(a, b):
    from day_order_math import estimate

    results = {}
    for i, name in enumerate(COLUMNS):
        delta = a[:, i] - b[:, i]
        results[name] = {
            "loss": estimate(a[:, i]),
            "lengthMatchedOther": estimate(b[:, i]),
            "difference": estimate(delta),
            "earlier": estimate(-delta),
        }
    return results


def direction(row):
    interval = row["difference"]["interval"]
    if interval is None:
        return "unavailable"
    lo, hi = interval
    if lo is None or hi is None:
        return "unavailable"
    return "positive" if lo > 0 else "negative" if hi < 0 else "unclear"


def decisions(table):
    links = {}
    for i, j in PAIRS:
        a, b = NAMES[i], NAMES[j]
        name = f"{a} before {b}"
        d = direction(table[name])
        first, second = direction(table[a]), direction(table[b])
        if d != "positive":
            outcome = "against" if d == "negative" else d
        elif first == "negative":
            outcome = "full"
        elif first == "unclear" and second == "positive":
            outcome = b + " is late"
        else:
            outcome = "pair only"
        links[name] = outcome
    return {
        **links,
        "fullSeekingRageSadnessChain": links["SEEKING before RAGE"]
        == links["RAGE before SADNESS"]
        == "full",
    }


def verified_overlap(table, panel):
    from day_cpu import DAY, differences
    from word_table_lane import read

    path = DAY.parents[1] / "engine/validation/readers-tp66-short-2026-11.json"
    old = read(path)["sources"][panel]["comparisons"]
    for new, prior in PREVIOUS.items():
        for arm in ("loss", "lengthMatchedOther", "difference"):
            if differences(table[new][arm], old[prior][arm]):
                raise ValueError(
                    f"Previously filed TP66 estimate differs for {panel}/{new}/{arm}"
                )
